import os

import pandas as pd

from sklearn.model_selection import train_test_split

from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

import joblib


# ----------------------------------------
# Load dataset
# ----------------------------------------

df = pd.read_csv(
    "data/mcb_test_dataset.csv"
)


print("Dataset loaded")

print(
    "Number of rows:",
    len(df)
)


# ----------------------------------------
# Features
# ----------------------------------------

features = [
    "rating",
    "voltage",
    "frequency",
    "resistance",
    "inductance",
    "reactance",
    "impedance",
    "power_factor",
    "test_multiplier",
    "test_current",
    "peak_current",
    "rms_current",
    "trip_time",
    "i2t"
]


X = df[features]

y = df["result"]


# ----------------------------------------
# Train/test split
# ----------------------------------------

X_train, X_test, y_train, y_test = train_test_split(

    X,
    y,

    test_size=0.20,

    random_state=42,

    stratify=y
)


print()
print(
    "Training samples:",
    len(X_train)
)

print(
    "Testing samples:",
    len(X_test)
)


# ----------------------------------------
# Random Forest
# ----------------------------------------

model = RandomForestClassifier(

    n_estimators=150,

    random_state=42,

    class_weight="balanced"
)


print()
print(
    "Training model..."
)


model.fit(
    X_train,
    y_train
)


# ----------------------------------------
# Prediction
# ----------------------------------------

y_pred = model.predict(
    X_test
)


# ----------------------------------------
# Accuracy
# ----------------------------------------

accuracy = accuracy_score(
    y_test,
    y_pred
)


print()
print(
    "================================"
)

print(
    "MODEL PERFORMANCE"
)

print(
    "================================"
)

print(
    "Accuracy:",
    round(
        accuracy * 100,
        2
    ),
    "%"
)


# ----------------------------------------
# Classification report
# ----------------------------------------

print()

print(
    classification_report(
        y_test,
        y_pred
    )
)


# ----------------------------------------
# Confusion matrix
# ----------------------------------------

print(
    "Confusion Matrix:"
)

print(
    confusion_matrix(
        y_test,
        y_pred
    )
)


# ----------------------------------------
# Feature importance
# ----------------------------------------

importance = pd.DataFrame({

    "feature": features,

    "importance": model.feature_importances_

})


importance = importance.sort_values(
    by="importance",
    ascending=False
)


print()

print(
    "Feature Importance:"
)

print(
    importance
)


# ----------------------------------------
# Save model
# ----------------------------------------

os.makedirs(
    "models",
    exist_ok=True
)


model_file = (
    "models/mcb_anomaly_model.pkl"
)


joblib.dump(
    model,
    model_file
)


print()

print(
    "Model saved to:",
    model_file
)