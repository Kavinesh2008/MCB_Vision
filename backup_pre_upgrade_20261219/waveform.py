import numpy as np


def generate_current_waveform(
    test_current,
    frequency=50,
    duration=0.1,
    samples=5000,
    trip_time=0.05,
    scenario="NORMAL"
):

    time = np.linspace(
        0,
        duration,
        samples
    )

    angular_frequency = 2 * np.pi * frequency

    # Basic AC waveform
    current = (
        test_current
        * np.sqrt(2)
        * np.sin(angular_frequency * time)
    )

    # --------------------------------
    # NORMAL TEST
    # --------------------------------

    if scenario == "NORMAL":

        current[time >= trip_time] = 0


    # --------------------------------
    # HIGH CURRENT
    # --------------------------------

    elif scenario == "HIGH CURRENT":

        current = (
            test_current
            * 1.5
            * np.sqrt(2)
            * np.sin(angular_frequency * time)
        )

        current[time >= trip_time] = 0


    # --------------------------------
    # DELAYED TRIP
    # --------------------------------

    elif scenario == "DELAYED TRIP":

        current[time >= trip_time] = 0

        delayed_time = trip_time + 0.03

        # Re-enable current until delayed trip
        mask = (
            (time >= trip_time) &
            (time < delayed_time)
        )

        current[mask] = (
            test_current
            * np.sqrt(2)
            * np.sin(
                angular_frequency * time[mask]
            )
        )

        current[time >= delayed_time] = 0


    # --------------------------------
    # FAILED TRIP
    # --------------------------------

    elif scenario == "FAILED TRIP":

        # Current continues
        # MCB does not open
        pass


    # --------------------------------
    # EXCESSIVE I2T
    # --------------------------------

    elif scenario == "EXCESSIVE I2T":

        current = (
            test_current
            * 1.3
            * np.sqrt(2)
            * np.sin(angular_frequency * time)
        )

        current[time >= trip_time] = 0


    # --------------------------------
    # ABNORMAL WAVEFORM
    # --------------------------------

    elif scenario == "ABNORMAL WAVEFORM":

        noise = np.random.normal(
            0,
            test_current * 0.15,
            samples
        )

        current = current + noise

        current[time >= trip_time] = 0


    return time, current