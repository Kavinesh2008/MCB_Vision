from electrical_model import (
    calculate_reactance,
    calculate_impedance,
    calculate_power_factor,
    calculate_test_current
)

from waveform import generate_current_waveform

import numpy as np


def run_test(
    rating,
    mcb_type,
    poles,
    voltage,
    frequency,
    resistance,
    inductance,
    multiplier,
    trip_time,
    scenario
):

    # --------------------------------
    # Test current
    # --------------------------------

    test_current = calculate_test_current(
        rating,
        multiplier
    )

    # Adjust simulation response based on MCB characteristic.
# These are prototype simulation parameters, not certification limits.

    type_factor = {
    "B": 0.95,
    "C": 1.00,
    "D": 1.10
}

    test_current *= type_factor.get(
    mcb_type,
    1.0
    )   
    # --------------------------------
    # Electrical calculations
    # --------------------------------

    reactance = calculate_reactance(
        frequency,
        inductance
    )

    impedance = calculate_impedance(
        resistance,
        reactance
    )

    power_factor = calculate_power_factor(
        resistance,
        impedance
    )


    # --------------------------------
    # Waveform
    # --------------------------------

    time, current = generate_current_waveform(
        test_current=test_current,
        frequency=frequency,
        trip_time=trip_time,
        scenario=scenario
    )


    # --------------------------------
    # Measurements
    # --------------------------------

    peak_current = np.max(
        np.abs(current)
    )

    rms_current = np.sqrt(
        np.mean(current ** 2)
    )


    # I²t
    i2t = np.trapezoid(
        current ** 2,
        time
    )


    # --------------------------------
    # Result classification
    # --------------------------------

    if scenario == "NORMAL":

        result = "PASS"

    elif scenario == "HIGH CURRENT":

        result = "FAIL"

    elif scenario == "DELAYED TRIP":

        result = "FAIL"

    elif scenario == "FAILED TRIP":

        result = "FAIL"

    elif scenario == "EXCESSIVE I2T":

        result = "FAIL"

    elif scenario == "ABNORMAL WAVEFORM":

        result = "ABNORMAL"

    else:

        result = "UNKNOWN"


    return {

        "rating": rating,

        "mcb_type": mcb_type,

        "poles": poles,

        "voltage": voltage,

        "test_current": test_current,

        "reactance": reactance,

        "impedance": impedance,

        "power_factor": power_factor,

        "peak_current": peak_current,

        "rms_current": rms_current,

        "i2t": i2t,

        "trip_time": trip_time,

        "scenario": scenario,

        "result": result,

        "time": time,

        "current": current
    }