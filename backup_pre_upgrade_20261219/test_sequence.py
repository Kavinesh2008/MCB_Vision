import time


def run_test_sequence(progress_callback=None):

    steps = [

        {
            "name": "SYSTEM PRE-CHECK",
            "description": "Checking MCB configuration and test parameters",
            "duration": 1
        },

        {
            "name": "SAFETY INTERLOCK CHECK",
            "description": "Verifying virtual safety interlocks",
            "duration": 1
        },

        {
            "name": "CONTACTOR K1 ON",
            "description": "Virtual contactor energized",
            "duration": 1
        },

        {
            "name": "FAULT CURRENT APPLIED",
            "description": "Virtual short-circuit current applied",
            "duration": 1
        },

        {
            "name": "WAVEFORM ACQUISITION",
            "description": "Capturing simulated voltage/current waveform",
            "duration": 2
        },

        {
            "name": "TRIP DETECTION",
            "description": "Detecting simulated MCB interruption",
            "duration": 1
        },

        {
            "name": "PARAMETER ANALYSIS",
            "description": "Calculating Ip, RMS current and I²t",
            "duration": 1
        },

        {
            "name": "IEC TEST ENGINE",
            "description": "Running prototype acceptance workflow",
            "duration": 1
        },

        {
            "name": "AI DIAGNOSTICS",
            "description": "Running ML classification",
            "duration": 1
        },

        {
            "name": "REPORT GENERATED",
            "description": "Saving test results to test history",
            "duration": 1
        }

    ]


    for index, step in enumerate(steps):

        if progress_callback:

            progress_callback(
                index + 1,
                len(steps),
                step["name"],
                step["description"]
            )

        time.sleep(
            step["duration"]
        )


    return True