from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from xgboost import XGBClassifier


class ModelManager:
    """Load and manage the four trained CICIDS2017 classification models."""

    MODEL_FILES = {
        "Logistic Regression": "cicids2017_logistic_regression_final.joblib",
        "Random Forest": "cicids2017_random_forest_final.joblib",
        "MLP": "cicids2017_mlp_final.joblib",
        "XGBoost": "cicids2017_xgboost_final.json",
    }

    def __init__(self, models_dir=None):
        project_root = Path(__file__).resolve().parents[2]
        self.models_dir = Path(models_dir) if models_dir else project_root / "models"

        self.models = {}
        self.scalers = {}
        self.requires_scaling = {}
        self.selected_features = None
        self.label_encoder = None
        self.class_names = None

        self.load_models()

    def load_models(self):
        """Load all model artifacts and validate their shared configuration."""

        reference_features = None
        reference_classes = None

        joblib_models = {
            "Logistic Regression",
            "Random Forest",
            "MLP",
        }

        for model_name in joblib_models:
            path = self.models_dir / self.MODEL_FILES[model_name]

            if not path.is_file():
                raise FileNotFoundError(f"Model file not found: {path}")

            artifact = joblib.load(path)

            required_keys = {
                "model",
                "scaler",
                "requires_scaling",
                "label_encoder",
                "selected_features",
            }

            missing_keys = required_keys - set(artifact.keys())

            if missing_keys:
                raise ValueError(
                    f"{model_name} artifact is missing keys: {missing_keys}"
                )

            features = list(artifact["selected_features"])
            classes = list(artifact["label_encoder"].classes_)

            if reference_features is None:
                reference_features = features
                reference_classes = classes
                self.label_encoder = artifact["label_encoder"]
            else:
                if features != reference_features:
                    raise ValueError(
                        f"{model_name} has a different feature order."
                    )

                if classes != reference_classes:
                    raise ValueError(
                        f"{model_name} has a different label order."
                    )

            self.models[model_name] = artifact["model"]
            self.scalers[model_name] = artifact["scaler"]
            self.requires_scaling[model_name] = bool(
                artifact["requires_scaling"]
            )

        self.selected_features = reference_features
        self.class_names = reference_classes

        xgb_path = self.models_dir / self.MODEL_FILES["XGBoost"]

        if not xgb_path.is_file():
            raise FileNotFoundError(f"XGBoost JSON not found: {xgb_path}")

        xgb_model = XGBClassifier()
        xgb_model.load_model(str(xgb_path))

        if xgb_model.n_features_in_ != len(self.selected_features):
            raise ValueError("XGBoost feature count does not match.")

        expected_classes = list(range(len(self.class_names)))

        if xgb_model.classes_.tolist() != expected_classes:
            raise ValueError("XGBoost class mapping does not match LabelEncoder.")

        self.models["XGBoost"] = xgb_model
        self.scalers["XGBoost"] = None
        self.requires_scaling["XGBoost"] = False

        print(f"Loaded {len(self.models)} models successfully.")
        print(f"Features: {len(self.selected_features)}")
        print(f"Classes: {len(self.class_names)}")

    def predict(self, model_name, features):
        """Predict labels and confidence scores for one model."""

        if model_name not in self.models:
            raise ValueError(f"Unknown model: {model_name}")

        if not isinstance(features, pd.DataFrame):
            raise TypeError("Features must be a pandas DataFrame.")

        if features.empty:
            raise ValueError("No flows available for prediction.")

        missing = [
            name for name in self.selected_features
            if name not in features.columns
        ]

        if missing:
            raise ValueError(f"Missing model features: {missing}")

        X = features[self.selected_features].copy()

        X = X.apply(pd.to_numeric, errors="coerce")

        values = X.to_numpy(dtype=np.float64)

        if not np.isfinite(values).all():
            raise ValueError("Features contain missing or infinite values.")

        model_input = values

        if self.requires_scaling[model_name]:
            scaler = self.scalers[model_name]

            if scaler is None:
                raise ValueError(f"Scaler is missing for {model_name}.")

            model_input = scaler.transform(values)

        model = self.models[model_name]

        class_ids = model.predict(model_input).astype(int)
        probabilities = model.predict_proba(model_input)
        confidence = probabilities.max(axis=1)

        labels = self.label_encoder.inverse_transform(class_ids)

        return pd.DataFrame({
            "Predicted_Class": class_ids,
            "Predicted_Label": labels,
            "Confidence": confidence,
        })

    def predict_all(self, features):
        """Run prediction using all four models."""

        return {
            model_name: self.predict(model_name, features)
            for model_name in self.models
        }
