from test_engine import run_test

import matplotlib.pyplot as plt


results = run_test(

    rating=16,

    mcb_type="C",

    poles="SP",

    voltage=230,

    frequency=50,

    resistance=0.5,

    inductance=0.002,

    multiplier=10,

    trip_time=0.05,

    scenario="ABNORMAL WAVEFORM"
)


print()
print("======================================")
print("        MCB VIRTUAL TEST")
print("======================================")

print(
    "MCB Rating      :",
    results["rating"],
    "A"
)

print(
    "MCB Type        :",
    results["mcb_type"]
)

print(
    "Poles           :",
    results["poles"]
)

print(
    "Voltage         :",
    results["voltage"],
    "V"
)

print(
    "Scenario        :",
    results["scenario"]
)

print("--------------------------------------")

print(
    "Test Current    :",
    round(results["test_current"], 2),
    "A"
)

print(
    "Reactance XL    :",
    round(results["reactance"], 4),
    "Ohm"
)

print(
    "Impedance       :",
    round(results["impedance"], 4),
    "Ohm"
)

print(
    "Power Factor    :",
    round(results["power_factor"], 3)
)

print("--------------------------------------")

print(
    "Peak Current    :",
    round(results["peak_current"], 2),
    "A"
)

print(
    "RMS Current     :",
    round(results["rms_current"], 2),
    "A"
)

print(
    "I²t             :",
    round(results["i2t"], 2),
    "A²s"
)

print(
    "Trip Time       :",
    results["trip_time"],
    "s"
)

print("--------------------------------------")

print(
    "TEST RESULT     :",
    results["result"]
)

print("======================================")


# Plot

plt.figure(figsize=(10, 5))

plt.plot(
    results["time"],
    results["current"]
)

plt.xlabel("Time (seconds)")

plt.ylabel("Current (A)")

plt.title(
    f"MCB Test - "
    f"{results['rating']}A Type {results['mcb_type']}"
)

plt.grid()

plt.show()