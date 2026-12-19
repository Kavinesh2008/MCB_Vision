"""Train the optional XGBoost screening model without replacing the legacy RF."""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "mcb_test_dataset.csv"
MODEL_PATH = ROOT / "models" / "mcb_xgboost_model.pkl"
FEATURE_ORDER = [
    "rating", "voltage", "frequency", "resistance", "inductance", "reactance",
    "impedance", "power_factor", "test_multiplier", "test_current", "peak_current",
    "rms_current", "trip_time", "i2t",
]


def train():
    data = pd.read_csv(DATA_PATH)
    missing = sorted(set(FEATURE_ORDER + ["result"]) - set(data.columns))
    if missing:
        raise ValueError(f"Dataset is missing required fields: {missing}")
    if data[FEATURE_ORDER + ["result"]].isna().any().any():
        raise ValueError("Training data contains missing feature or result values")

    labels = LabelEncoder()
    y = labels.fit_transform(data["result"].astype(str))
    X_train, X_valid, y_train, y_valid = train_test_split(
        data[FEATURE_ORDER], y, test_size=0.2, random_state=42, stratify=y
    )
    model = XGBClassifier(
        n_estimators=260,
        max_depth=5,
        learning_rate=0.055,
        subsample=0.9,
        colsample_bytree=0.9,
        objective="multi:softprob",
        eval_metric="mlogloss",
        random_state=42,
        n_jobs=4,
    )
    model.fit(X_train, y_train)
    predicted = model.predict(X_valid)
    bundle = {
        "model": model,
        "label_encoder": labels,
        "feature_order": FEATURE_ORDER,
        "class_labels": labels.classes_.tolist(),
        "model_name": "XGBoostClassifier",
        "validation_accuracy": float(accuracy_score(y_valid, predicted)),
        "validation_report": classification_report(
            y_valid, predicted, target_names=labels.classes_, output_dict=True, zero_division=0
        ),
    }
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, MODEL_PATH)
    print(f"Saved {MODEL_PATH}")
    print(f"Rows: {len(data)} | Features: {len(FEATURE_ORDER)} | Classes: {labels.classes_.tolist()}")
    print(f"Stratified holdout accuracy: {bundle['validation_accuracy']:.3f}")
    return bundle


if __name__ == "__main__":
    train()
