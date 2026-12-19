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

    configured_trip_time = trip_time
    observed_trip_time = configured_trip_time + 0.03 if scenario == "DELAYED TRIP" else configured_trip_time

    time, current = generate_current_waveform(
        test_current=test_current,
        frequency=frequency,
        trip_time=configured_trip_time,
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
    integrate = getattr(np, "trapezoid", None) or np.trapz
    i2t = integrate(current ** 2, time)

    trip_time = observed_trip_time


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

    trip_detected = scenario != "FAILED TRIP"
    final_mcb_state = "TRIPPED" if trip_detected else "NO TRIP"
    events = [
        {"stage": "SYSTEM READY", "system": "READY", "contactor": "OFF", "mcb": "READY", "current": 0.0, "duration_ms": 250},
        {"stage": "PRE-CHECK", "system": "PRE-CHECK", "contactor": "OFF", "mcb": "READY", "current": 0.0, "duration_ms": 350},
        {"stage": "K1 CONTACTOR CLOSED", "system": "ARMED", "contactor": "ON", "mcb": "READY", "current": 0.0, "duration_ms": 350},
        {"stage": "CURRENT APPLIED", "system": "TESTING", "contactor": "ON", "mcb": "TESTING", "current": float(test_current), "duration_ms": 1400},
    ]

    if trip_detected:
        events.append({"stage": "MCB TRIP DETECTED", "system": "TRIPPED", "contactor": "ON", "mcb": "TRIPPED", "current": 0.0, "duration_ms": 650})
        events.append({"stage": "K1 CONTACTOR OPEN", "system": "ANALYSIS", "contactor": "OFF", "mcb": "TRIPPED", "current": 0.0, "duration_ms": 350})
    else:
        events.append({"stage": "TRIP TIMEOUT", "system": "FAULT", "contactor": "ON", "mcb": "NO TRIP", "current": float(test_current), "duration_ms": 800})
        events.append({"stage": "K1 CONTACTOR OPEN", "system": "FAULT", "contactor": "OFF", "mcb": "NO TRIP", "current": 0.0, "duration_ms": 350})

    events.append({"stage": "TEST COMPLETE", "system": "TEST COMPLETE" if result != "FAIL" else "FAULT", "contactor": "OFF", "mcb": final_mcb_state, "current": 0.0, "duration_ms": 0})


    return {

        "rating": rating,

        "mcb_type": mcb_type,

        "poles": poles,

        "voltage": voltage,

        "frequency": frequency,

        "resistance": resistance,

        "inductance": inductance,

        "multiplier": multiplier,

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

        "trip_detected": trip_detected,

        "event_reason": "MCB did not trip before the simulation timeout" if not trip_detected else "",

        "events": events,

        "time": time,

        "current": current
    }
