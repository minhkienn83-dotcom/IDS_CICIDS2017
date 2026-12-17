import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "cicids2017_random_forest_final.joblib"
DEFAULT_OUTPUT = ROOT / "results" / "demo_predictions.csv"

mapping = {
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
    "min_seg_size_forward": "Fwd Seg Size Min"
}


def main():
    parser = argparse.ArgumentParser(
        description="Predict network traffic using the CIC-IDS2017 Random Forest model."
    )
    parser.add_argument("--input", required=True, help="Path to CICFlowMeter CSV file")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT),
                        help="Path to save prediction CSV")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)

    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")
    if not input_path.exists():
        raise FileNotFoundError(f"Input CSV not found: {input_path}")

    print("[1/5] Loading model...")
    artifact = joblib.load(MODEL_PATH)
    model = artifact["model"]
    features = artifact["selected_features"]
    encoder = artifact["label_encoder"]

    print("[2/5] Reading CICFlowMeter CSV...")
    df = pd.read_csv(input_path)
    df = df.rename(columns={v: k for k, v in mapping.items()})

    missing = [f for f in features if f not in df.columns]
    if missing:
        raise ValueError(f"Missing features: {missing}")

    X = df[features].apply(pd.to_numeric, errors="coerce")
    X = X.replace([np.inf, -np.inf], np.nan)

    if X.isna().any().any():
        bad = X.columns[X.isna().any()].tolist()
        raise ValueError(f"Input contains NaN/Infinity. Check columns: {bad}")

    print("[3/5] Predicting...")
    predicted_encoded = model.predict(X)
    predicted_labels = encoder.inverse_transform(
        np.asarray(predicted_encoded, dtype=int)
    )

    result_columns = [
        "Flow ID", "Src IP", "Source Port",
        "Dst IP", "Destination Port", "Protocol"
    ]
    result = df[result_columns].copy()
    result["Predicted_Label"] = predicted_labels

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(X)
        result["Confidence"] = probabilities.max(axis=1)

    print("[4/5] Saving results...")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_path, index=False, encoding="utf-8-sig")

    print("[5/5] DONE")
    print("\n=== PREDICTION RESULTS ===")
    print(result.to_string(index=False))
    print("\nSaved to:", output_path)


if __name__ == "__main__":
    main()
