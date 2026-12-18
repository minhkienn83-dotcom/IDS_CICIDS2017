
from pathlib import Path
import json

import pandas as pd


class ResultExporter:
    """Export and retrieve IDS analysis results."""

    def __init__(self, results_dir=None):
        project_root = Path(__file__).resolve().parents[2]

        self.results_dir = Path(
            results_dir
            if results_dir
            else project_root / "demo" / "terminal_results"
        )

        self.results_dir.mkdir(parents=True, exist_ok=True)

    def get_session_dir(self, analysis_id):
        """Return the directory of an analysis session."""

        if not analysis_id or Path(analysis_id).name != analysis_id:
            raise ValueError("Invalid analysis ID.")

        session_dir = self.results_dir / analysis_id

        if not session_dir.is_dir():
            raise FileNotFoundError(
                f"Analysis session not found: {analysis_id}"
            )

        return session_dir

    def export_predictions(self, analysis_id, predictions):
        """Export a prediction DataFrame to CSV."""

        session_dir = self.get_session_dir(analysis_id)

        if not isinstance(predictions, pd.DataFrame):
            raise TypeError("Predictions must be a pandas DataFrame.")

        if predictions.empty:
            raise ValueError("Prediction table is empty.")

        output_path = session_dir / "predictions.csv"

        predictions.to_csv(
            output_path,
            index=False,
            encoding="utf-8-sig",
        )

        return output_path

    def export_summary(self, analysis_id, summary):
        """Export an analysis summary to JSON."""

        session_dir = self.get_session_dir(analysis_id)

        if not isinstance(summary, dict):
            raise TypeError("Summary must be a dictionary.")

        output_path = session_dir / "summary.json"

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(
                summary,
                file,
                ensure_ascii=False,
                indent=4,
                default=str,
            )

        return output_path

    def load_summary(self, analysis_id):
        """Load the summary of an existing analysis session."""

        session_dir = self.get_session_dir(analysis_id)
        summary_path = session_dir / "summary.json"

        if not summary_path.is_file():
            raise FileNotFoundError(
                f"Summary file not found: {summary_path}"
            )

        with open(summary_path, "r", encoding="utf-8") as file:
            return json.load(file)

    def load_predictions(self, analysis_id):
        """Load prediction results from CSV."""

        session_dir = self.get_session_dir(analysis_id)
        predictions_path = session_dir / "predictions.csv"

        if not predictions_path.is_file():
            raise FileNotFoundError(
                f"Predictions file not found: {predictions_path}"
            )

        dataframe = pd.read_csv(predictions_path)

        if dataframe.empty:
            raise ValueError("Predictions file contains no data.")

        return dataframe

    def validate_session(self, analysis_id):
        """Check whether all expected session files exist."""

        session_dir = self.get_session_dir(analysis_id)

        required_files = [
            "benign_ssh.pcap",
            "flows.csv",
            "predictions.csv",
            "summary.json",
            "metadata.json",
        ]

        # The source PCAP can have a different filename.
        metadata_path = session_dir / "metadata.json"

        if metadata_path.is_file():
            with open(metadata_path, "r", encoding="utf-8") as file:
                metadata = json.load(file)

            source_path = metadata.get("files", {}).get("source_pcap")

            if source_path:
                required_files[0] = Path(source_path).name

        file_status = {
            filename: (session_dir / filename).is_file()
            for filename in required_files
        }

        return {
            "analysis_id": analysis_id,
            "valid": all(file_status.values()),
            "files": file_status,
        }

    def list_sessions(self):
        """List available analysis sessions."""

        if not self.results_dir.exists():
            return []

        sessions = []

        for session_dir in self.results_dir.iterdir():
            if not session_dir.is_dir():
                continue

            summary_path = session_dir / "summary.json"

            if not summary_path.is_file():
                continue

            try:
                with open(summary_path, "r", encoding="utf-8") as file:
                    summary = json.load(file)

                sessions.append({
                    "analysis_id": session_dir.name,
                    "created_at": summary.get("created_at"),
                    "pcap_filename": summary.get(
                        "pcap_info", {}
                    ).get("filename"),
                    "total_flows": summary.get(
                        "flow_info", {}
                    ).get("total_flows", 0),
                })

            except (OSError, json.JSONDecodeError):
                continue

        sessions.sort(
            key=lambda item: item.get("created_at") or "",
            reverse=True,
        )

        return sessions
