from pathlib import Path

import numpy as np
import pandas as pd


class DataPreprocessor:
    """Prepare CICFlowMeter CSV data for IDS models."""

    def __init__(self, selected_features):
        self.selected_features = list(selected_features)

        if len(self.selected_features) != 67:
            raise ValueError(
                f"Expected 67 model features, got {len(self.selected_features)}."
            )

        if len(set(self.selected_features)) != len(self.selected_features):
            raise ValueError("Model feature list contains duplicate names.")

        self.column_aliases = {
            "Source Port": "Src Port",
            "Destination Port": "Dst Port",
            "Total Fwd Packets": "Total Fwd Packet",
            "Total Backward Packets": "Total Bwd packets",
            "Total Length of Fwd Packets": "Total Length of Fwd Packet",
            "Total Length of Bwd Packets": "Total Length of Bwd Packet",
            "Min Packet Length": "Packet Length Min",
            "Max Packet Length": "Packet Length Max",
            "CWE Flag Count": "CWR Flag Count",
            "Avg Fwd Segment Size": "Fwd Segment Size Avg",
            "Avg Bwd Segment Size": "Bwd Segment Size Avg",
            "Init_Win_bytes_forward": "FWD Init Win Bytes",
            "Init_Win_bytes_backward": "Bwd Init Win Bytes",
            "act_data_pkt_fwd": "Fwd Act Data Pkts",
            "min_seg_size_forward": "Fwd Seg Size Min",
        }

        self.metadata_columns = [
            "Flow ID",
            "Src IP",
            "Source IP",
            "Dst IP",
            "Destination IP",
            "Src Port",
            "Source Port",
            "Dst Port",
            "Destination Port",
            "Timestamp",
            "Label",
        ]

    def load_csv(self, csv_path):
        path = Path(csv_path)

        if not path.is_file():
            raise FileNotFoundError(f"CSV file not found: {path}")

        try:
            dataframe = pd.read_csv(path)
        except Exception as exc:
            raise ValueError(f"Cannot read CSV file: {exc}") from exc

        if dataframe.empty:
            raise ValueError("CSV file contains no flows.")

        return dataframe

    def prepare(self, dataframe):
        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        if dataframe.empty:
            raise ValueError("Input contains no flows.")

        if dataframe.columns.duplicated().any():
            duplicates = dataframe.columns[
                dataframe.columns.duplicated()
            ].tolist()
            raise ValueError(f"Duplicate CSV columns: {duplicates}")

        dataframe = dataframe.copy()

        for target, alias in self.column_aliases.items():
            if target not in dataframe.columns and alias in dataframe.columns:
                dataframe = dataframe.rename(columns={alias: target})

        missing = [
            feature
            for feature in self.selected_features
            if feature not in dataframe.columns
        ]

        if missing:
            raise ValueError(
                "Missing model features:\n" + "\n".join(missing)
            )

        features = dataframe[self.selected_features].copy()

        for column in features.columns:
            features[column] = pd.to_numeric(
                features[column], errors="coerce"
            )

        invalid_mask = features.isna()

        if invalid_mask.any().any():
            invalid_columns = invalid_mask.sum()
            invalid_columns = invalid_columns[
                invalid_columns > 0
            ].to_dict()

            raise ValueError(
                f"Missing or non-numeric feature values: {invalid_columns}"
            )

        values = features.to_numpy(dtype=np.float64)

        if not np.isfinite(values).all():
            raise ValueError("Feature data contains Infinity values.")

        metadata_columns = [
            column
            for column in self.metadata_columns
            if column in dataframe.columns
        ]

        metadata = dataframe[metadata_columns].copy()

        return features, metadata

    def process_csv(self, csv_path):
        dataframe = self.load_csv(csv_path)
        features, metadata = self.prepare(dataframe)

        return {
            "features": features,
            "metadata": metadata,
            "total_flows": len(features),
            "feature_count": len(self.selected_features),
        }
