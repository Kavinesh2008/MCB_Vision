SCENARIOS = {

    "NORMAL": {

        "test_multiplier": 10,
        "trip_time": 0.010,
        "waveform_factor": 1.0

    },

    "HIGH_CURRENT": {

        "test_multiplier": 20,
        "trip_time": 0.010,
        "waveform_factor": 1.0

    },

    "SLOW_TRIP": {

        "test_multiplier": 10,
        "trip_time": 0.080,
        "waveform_factor": 1.0

    },

    "ABNORMAL": {

        "test_multiplier": 10,
        "trip_time": 0.030,
        "waveform_factor": 1.5

    }

}


print()
print("================================")
print("       MCB TEST SCENARIOS")
print("================================")

for name in SCENARIOS:

    print(
        f"- {name}"
    )