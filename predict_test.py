import joblib
import pandas as pd


# ----------------------------------------
# Load trained model
# ----------------------------------------

model = joblib.load(
    "models/mcb_anomaly_model.pkl"
)


# ----------------------------------------
# New virtual test
# ----------------------------------------

new_test = pd.DataFrame([{

    "rating": 16,

    "voltage": 230,

    "frequency": 50,

    "resistance": 0.5,

    "inductance": 0.002,

    "reactance": 0.628,

    "impedance": 0.8,

    "power_factor": 0.62,

    "test_multiplier": 10,

    "test_current": 160,

    "peak_current": 226,

    "rms_current": 160,

    "trip_time": 0.015,

    "i2t": 5000

}])


# ----------------------------------------
# Prediction
# ----------------------------------------

prediction = model.predict(
    new_test
)[0]


probabilities = model.predict_proba(
    new_test
)[0]


classes = model.classes_


print()
print(
    "================================"
)

print(
    "       AI TEST ANALYSIS"
)

print(
    "================================"
)

print()

print(
    "AI Prediction:",
    prediction
)

print()

print(
    "Confidence:"
)

for class_name, probability in zip(
    classes,
    probabilities
):

    print(
        f"{class_name}: "
        f"{probability * 100:.2f}%"
    )

print()

print(
    "================================"
)