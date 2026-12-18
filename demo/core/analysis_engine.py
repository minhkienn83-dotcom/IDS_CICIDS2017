
from pathlib import Path
from datetime import datetime
import json
import shutil
import uuid

import pandas as pd

from demo.core.pcap_processor import PCAPProcessor
from demo.core.data_preprocessor import DataPreprocessor
from demo.core.model_manager import ModelManager


class AnalysisEngine:
    """Coordinate PCAP conversion, preprocessing and IDS predictions."""

    def __init__(
        self,
        results_dir=None,
        models_dir=None,
        cfm_bin=None,
    ):
        self.project_root = Path(__file__).resolve().parents[2]

        self.results_dir = Path(
            results_dir
            if results_dir
            else self.project_root / "demo" / "terminal_results"
        )

        self.results_dir.mkdir(parents=True, exist_ok=True)

        self.model_manager = ModelManager(models_dir=models_dir)

        self.preprocessor = DataPreprocessor(
            self.model_manager.selected_features
        )

        self.pcap_processor = PCAPProcessor(cfm_bin=cfm_bin)

    @staticmethod
    def _json_safe(value):
        """Convert common Python and pandas values into JSON-safe values."""

        if isinstance(value, Path):
            return str(value)

        if isinstance(value, (pd.Timestamp, datetime)):
            return value.isoformat()

        if hasattr(value, "item"):
            return value.item()

        return value

    def _save_json(self, path, data):
        with open(path, "w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4,
                default=self._json_safe,
            )

    @staticmethod
    def _build_model_summary(predictions):
        summary = {}

        for model_name, dataframe in predictions.items():
            distribution = (
                dataframe["Predicted_Label"]
                .value_counts()
                .to_dict()
            )

            summary[model_name] = {
                "total_flows": len(dataframe),
                "prediction_distribution": distribution,
                "average_confidence": float(
                    dataframe["Confidence"].mean()
                ),
                "confidence_percent": float(
                    dataframe["Confidence"].mean() * 100
                ),
            }

        return summary

    @staticmethod
    def _build_agreement(predictions, total_flows):
        model_names = list(predictions.keys())
        agreement_count = 0
        disagreement_count = 0
        flow_details = []

        for flow_index in range(total_flows):
            labels = {
                name: str(
                    predictions[name].iloc[flow_index]["Predicted_Label"]
                )
                for name in model_names
            }

            unique_labels = set(labels.values())
            is_agreement = len(unique_labels) == 1

            if is_agreement:
                agreement_count += 1
            else:
                disagreement_count += 1

            flow_details.append({
                "flow_index": flow_index + 1,
                "agreement": is_agreement,
                "predictions": labels,
            })

        return {
            "total_flows": total_flows,
            "agreement_flows": agreement_count,
            "disagreement_flows": disagreement_count,
            "agreement_percent": (
                agreement_count / total_flows * 100
                if total_flows else 0
            ),
            "flow_details": flow_details,
        }

    def analyze(self, pcap_path):
        """Run a complete analysis for one PCAP file."""

        pcap_path = Path(pcap_path).resolve()

        if not pcap_path.is_file():
            raise FileNotFoundError(f"PCAP file not found: {pcap_path}")

        analysis_id = (
            datetime.now().strftime("%Y%m%d_%H%M%S")
            + "_"
            + uuid.uuid4().hex[:8]
        )

        session_dir = self.results_dir / analysis_id
        session_dir.mkdir(parents=True, exist_ok=False)

        source_copy = session_dir / pcap_path.name
        flows_csv = session_dir / "flows.csv"
        predictions_csv = session_dir / "predictions.csv"
        summary_json = session_dir / "summary.json"
        metadata_json = session_dir / "metadata.json"

        try:
            # Preserve the original PCAP in this analysis session.
            shutil.copy2(pcap_path, source_copy)

            # Convert PCAP into CICFlowMeter flow CSV.
            conversion = self.pcap_processor.process(
                pcap_path=source_copy,
                output_dir=session_dir,
            )

            generated_csv = Path(conversion["csv_path"])

            if not generated_csv.is_file():
                raise FileNotFoundError(
                    f"Generated flow CSV not found: {generated_csv}"
                )

            # Preserve a consistent filename for the analysis session.
            if generated_csv != flows_csv:
                shutil.move(str(generated_csv), str(flows_csv))

            # Load and prepare the 67 model features.
            processed = self.preprocessor.process_csv(flows_csv)

            features = processed["features"]
            flow_metadata = processed["metadata"]

            # Run all four models.
            predictions = self.model_manager.predict_all(features)

            # Combine predictions into one table.
            prediction_table = pd.DataFrame(index=features.index)

            if not flow_metadata.empty:
                prediction_table = pd.concat(
                    [prediction_table, flow_metadata],
                    axis=1,
                )

            for model_name, dataframe in predictions.items():
                prefix = model_name.replace(" ", "_").replace("-", "_")

                prediction_table[f"{prefix}_Label"] = (
                    dataframe["Predicted_Label"].values
                )

                prediction_table[f"{prefix}_Confidence"] = (
                    dataframe["Confidence"].values
                )

            prediction_table.to_csv(
                predictions_csv,
                index=False,
                encoding="utf-8-sig",
            )

            # Build analysis summaries.
            model_summary = self._build_model_summary(predictions)

            agreement = self._build_agreement(
                predictions,
                len(features),
            )

            pcap_info = {
                "filename": pcap_path.name,
                "original_path": str(pcap_path),
                "copied_path": str(source_copy),
                "size_bytes": pcap_path.stat().st_size,
            }

            flow_info = {
                "total_flows": len(features),
                "feature_count": len(features.columns),
            }

            files = {
                "source_pcap": str(source_copy),
                "flows_csv": str(flows_csv),
                "predictions_csv": str(predictions_csv),
                "summary_json": str(summary_json),
                "metadata_json": str(metadata_json),
            }

            summary = {
                "analysis_id": analysis_id,
                "created_at": datetime.now().isoformat(),
                "pcap_info": pcap_info,
                "flow_info": flow_info,
                "model_summary": model_summary,
                "agreement": agreement,
            }

            metadata = {
                "analysis_id": analysis_id,
                "status": "completed",
                "models": list(predictions.keys()),
                "features": self.model_manager.selected_features,
                "classes": self.model_manager.class_names,
                "pcap_processor": {
                    "csv_size_bytes": conversion["csv_size"],
                    "return_code": 0,
                },
                "files": files,
            }

            self._save_json(summary_json, summary)
            self._save_json(metadata_json, metadata)

            return {
                "analysis_id": analysis_id,
                "session_dir": session_dir,
                "pcap_info": pcap_info,
                "flow_info": flow_info,
                "predictions": predictions,
                "prediction_table": prediction_table,
                "model_summary": model_summary,
                "agreement": agreement,
                "files": files,
                "summary": summary,
                "metadata": metadata,
            }

        except Exception:
            # Remove incomplete session data to avoid misleading history.
            shutil.rmtree(session_dir, ignore_errors=True)
            raise
