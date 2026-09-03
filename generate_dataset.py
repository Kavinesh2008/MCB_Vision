import os
import random
import numpy as np
import pandas as pd


# ----------------------------------------
# Configuration options
# ----------------------------------------

MCB_RATINGS = [
    0.5, 1, 2, 4, 6, 10,
    16, 20, 25, 32, 40, 50, 63
]

MCB_TYPES = [
    "B",
    "C",
    "D"
]

POLES = [
    "SP",
    "SPN",
    "DP",
    "TP",
    "FP"
]

VOLTAGES = [
    230,
    400
]

SCENARIOS = [
    "NORMAL",
    "HIGH CURRENT",
    "DELAYED TRIP",
    "FAILED TRIP",
    "EXCESSIVE I2T",
    "ABNORMAL WAVEFORM"
]


# ----------------------------------------
# Generate one virtual test
# ----------------------------------------

def generate_test(test_id):

    rating = random.choice(MCB_RATINGS)

    mcb_type = random.choice(MCB_TYPES)

    poles = random.choice(POLES)

    voltage = random.choice(VOLTAGES)

    frequency = 50

    # Random R and L values
    resistance = random.uniform(
        0.1,
        1.0
    )

    inductance = random.uniform(
        0.001,
        0.008
    )

    # Test multiplier
    multiplier = random.choice([
        5,
        6,
        8,
        10,
        12
    ])


    # ----------------------------------------
    # Electrical calculations
    # ----------------------------------------

    reactance = (
        2
        * np.pi
        * frequency
        * inductance
    )

    impedance = np.sqrt(
        resistance ** 2
        + reactance ** 2
    )

    power_factor = (
        resistance / impedance
    )


    # ----------------------------------------
    # Base test current
    # ----------------------------------------

    test_current = (
        rating
        * multiplier
    )


    # Characteristic influence
    type_factor = {
        "B": 0.95,
        "C": 1.00,
        "D": 1.10
    }

    test_current *= type_factor[mcb_type]


    # ----------------------------------------
    # Select test scenario
    # ----------------------------------------

    scenario = random.choice(
        SCENARIOS
    )


    # ----------------------------------------
    # Trip time
    # ----------------------------------------

    if scenario == "NORMAL":

        trip_time = random.uniform(
            0.002,
            0.006
        )

    elif scenario == "HIGH CURRENT":

        trip_time = random.uniform(
            0.002,
            0.006
        )

    elif scenario == "DELAYED TRIP":

        trip_time = random.uniform(
            0.010,
            0.020
        )

    elif scenario == "FAILED TRIP":

        trip_time = random.uniform(
            0.080,
            0.100
        )

    elif scenario == "EXCESSIVE I2T":

        trip_time = random.uniform(
            0.008,
            0.015
        )

    else:

        trip_time = random.uniform(
            0.003,
            0.008
        )


    # ----------------------------------------
    # Peak current
    # ----------------------------------------

    if scenario == "HIGH CURRENT":

        peak_current = (
            test_current
            * np.sqrt(2)
            * random.uniform(
                1.3,
                1.6
            )
        )

    else:

        peak_current = (
            test_current
            * np.sqrt(2)
            * random.uniform(
                0.90,
                1.10
            )
        )


    # ----------------------------------------
    # RMS current
    # ----------------------------------------

    rms_current = (
        test_current
        * random.uniform(
            0.90,
            1.10
        )
    )


    # ----------------------------------------
    # I²t
    # ----------------------------------------

    i2t = (
        rms_current ** 2
        * trip_time
    )


    # Add extra I²t for excessive condition

    if scenario == "EXCESSIVE I2T":

        i2t *= random.uniform(
            2.0,
            3.0
        )


    # ----------------------------------------
    # Abnormal waveform
    # ----------------------------------------

    if scenario == "ABNORMAL WAVEFORM":

        peak_current *= random.uniform(
            1.15,
            1.40
        )

        rms_current *= random.uniform(
            1.10,
            1.30
        )


    # ----------------------------------------
    # Classification
    # ----------------------------------------

    if scenario == "NORMAL":

        result = "NORMAL"

    elif scenario == "ABNORMAL WAVEFORM":

        result = "ABNORMAL"

    else:

        result = "FAIL"


    return {

        "test_id": test_id,

        "rating": rating,

        "mcb_type": mcb_type,

        "poles": poles,

        "voltage": voltage,

        "frequency": frequency,

        "resistance": resistance,

        "inductance": inductance,

        "reactance": reactance,

        "impedance": impedance,

        "power_factor": power_factor,

        "test_multiplier": multiplier,

        "test_current": test_current,

        "peak_current": peak_current,

        "rms_current": rms_current,

        "trip_time": trip_time,

        "i2t": i2t,

        "scenario": scenario,

        "result": result
    }


# ----------------------------------------
# Generate dataset
# ----------------------------------------

def generate_dataset(number_of_tests=3000):

    data = []

    for i in range(
        1,
        number_of_tests + 1
    ):

        data.append(
            generate_test(i)
        )

    return pd.DataFrame(data)


# ----------------------------------------
# Main
# ----------------------------------------

if __name__ == "__main__":

    os.makedirs(
        "data",
        exist_ok=True
    )

    df = generate_dataset(3000)

    output_file = (
        "data/mcb_test_dataset.csv"
    )

    df.to_csv(
        output_file,
        index=False
    )

    print()
    print(
        "Dataset generated successfully!"
    )

    print(
        "Rows:",
        len(df)
    )

    print(
        "Columns:",
        len(df.columns)
    )

    print()
    print(
        "Result distribution:"
    )

    print(
        df["result"].value_counts()
    )

    print()
    print(
        "Saved to:",
        output_file
    )