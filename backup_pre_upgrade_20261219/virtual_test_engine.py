import math
import numpy as np


def run_test(
    voltage,
    frequency,
    resistance,
    inductance,
    rating,
    test_multiplier
):

    # Inductive reactance
    reactance = 2 * math.pi * frequency * inductance

    # Total impedance
    impedance = math.sqrt(
        resistance ** 2 +
        reactance ** 2
    )

    # Power factor
    power_factor = resistance / impedance

    # RMS current
    rms_current = voltage / impedance

    # Test target
    test_current = rating * test_multiplier

    # Peak current
    peak_current = rms_current * math.sqrt(2)

    # Approximate I2t over 10 ms
    duration = 0.010

    i2t = (rms_current ** 2) * duration

    return {
        "test_current": test_current,
        "rms_current": rms_current,
        "peak_current": peak_current,
        "resistance": resistance,
        "reactance": reactance,
        "inductance": inductance,
        "impedance": impedance,
        "power_factor": power_factor,
        "i2t": i2t
    }


result = run_test(
    voltage=230,
    frequency=50,
    resistance=2,
    inductance=0.01,
    rating=5,
    test_multiplier=10
)

print("\n==============================")
print("       MCB VIRTUAL TEST")
print("==============================")

for key, value in result.items():
    print(f"{key:20}: {value:.3f}")

import matplotlib.pyplot as plt


def generate_waveform(rms_current, frequency, duration=0.1):

    time = np.linspace(
        0,
        duration,
        2000
    )

    peak = rms_current * math.sqrt(2)

    current = peak * np.sin(
        2 * math.pi * frequency * time
    )

    return time, current


time, current = generate_waveform(
    result["rms_current"],
    50
)

plt.figure(figsize=(10, 4))

plt.plot(
    time,
    current
)

plt.title("MCB Short-Circuit Current Waveform")
plt.xlabel("Time (seconds)")
plt.ylabel("Current (A)")

plt.grid(True)

plt.show()