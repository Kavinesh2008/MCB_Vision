import joblib
import pandas as pd
import math
import numpy as np
import matplotlib.pyplot as plt


# ==========================================
# LOAD ML MODEL
# ==========================================

model = joblib.load(
    "models/mcb_anomaly_model.pkl"
)


# ==========================================
# MCB CONFIGURATION
# ==========================================

rating = 5
voltage = 230
frequency = 50

test_multiplier = 10

resistance = 2.0
inductance = 0.01


# ==========================================
# ELECTRICAL CALCULATIONS
# ==========================================

reactance = (
    2 * math.pi *
    frequency *
    inductance
)

impedance = math.sqrt(
    resistance ** 2 +
    reactance ** 2
)

power_factor = (
    resistance / impedance
)

rms_current = (
    voltage / impedance
)

peak_current = (
    rms_current * math.sqrt(2)
)

test_current = (
    rating * test_multiplier
)


# ==========================================
# SIMULATED TRIP
# ==========================================

trip_time = 0.010

i2t = (
    rms_current ** 2
) * trip_time


# ==========================================
# ML INPUT
# ==========================================

features = pd.DataFrame([{

    "rating": rating,
    "voltage": voltage,
    "frequency": frequency,
    "resistance": resistance,
    "inductance": inductance,
    "reactance": reactance,
    "impedance": impedance,
    "power_factor": power_factor,
    "test_multiplier": test_multiplier,
    "test_current": test_current,
    "peak_current": peak_current,
    "rms_current": rms_current,
    "trip_time": trip_time,
    "i2t": i2t

}])


# ==========================================
# AI PREDICTION
# ==========================================

prediction = model.predict(features)[0]

probabilities = model.predict_proba(features)[0]

classes = model.classes_

confidence = max(probabilities) * 100


# ==========================================
# CURRENT WAVEFORM
# ==========================================

duration = 0.1

time = np.linspace(
    0,
    duration,
    2000
)

current = (
    peak_current *
    np.sin(
        2 *
        np.pi *
        frequency *
        time
    )
)


# ==========================================
# DISPLAY
# ==========================================

print()

print("========================================")
print("          MCB-VISION AI ANALYSIS")
print("========================================")

print()

print("MCB CONFIGURATION")
print("----------------------------------------")

print(f"Rating          : {rating} A")
print(f"Voltage         : {voltage} V")
print(f"Frequency       : {frequency} Hz")
print(f"Test Multiplier : {test_multiplier}x")

print()

print("ELECTRICAL PARAMETERS")
print("----------------------------------------")

print(f"Resistance      : {resistance:.3f} Ω")
print(f"Inductance      : {inductance:.3f} H")
print(f"Reactance       : {reactance:.3f} Ω")
print(f"Impedance       : {impedance:.3f} Ω")
print(f"Power Factor    : {power_factor:.3f}")

print()

print("TEST RESULTS")
print("----------------------------------------")

print(f"Test Current    : {test_current:.2f} A")
print(f"RMS Current     : {rms_current:.2f} A")
print(f"Peak Current    : {peak_current:.2f} A")
print(f"I²t             : {i2t:.2f} A²s")
print(f"Trip Time       : {trip_time * 1000:.2f} ms")

print()

print("AI ANALYSIS")
print("----------------------------------------")

print(f"Prediction      : {prediction}")
print(f"Confidence      : {confidence:.2f}%")

print()

print("Class Probabilities:")

for class_name, probability in zip(
    classes,
    probabilities
):

    print(
        f"{class_name:10} : "
        f"{probability * 100:.2f}%"
    )

print()

print("Generating current waveform...")

print("========================================")


# ==========================================
# PLOT WAVEFORM
# ==========================================

plt.figure(figsize=(10, 5))

plt.plot(
    time * 1000,
    current
)

plt.axvline(
    trip_time * 1000,
    linestyle="--",
    label="Simulated Trip"
)

plt.title(
    "MCB Short-Circuit Current Waveform"
)

plt.xlabel(
    "Time (ms)"
)

plt.ylabel(
    "Current (A)"
)

plt.grid(True)

plt.legend()

plt.tight_layout()

plt.show()