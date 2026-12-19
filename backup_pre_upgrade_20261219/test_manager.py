import csv
import os
from datetime import datetime


HISTORY_FILE = "data/test_history.csv"


def initialize_history():

    os.makedirs("data", exist_ok=True)

    if not os.path.exists(HISTORY_FILE):

        with open(
            HISTORY_FILE,
            "w",
            newline=""
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "Test ID",
                "Timestamp",
                "Rating",
                "MCB Type",
                "Voltage",
                "Scenario",
                "Test Current",
                "RMS Current",
                "Peak Current",
                "Trip Time",
                "I2t",
                "Power Factor",
                "IEC Result",
                "AI Result",
                "AI Confidence"
            ])


def save_test(result):

    initialize_history()

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    test_id = (
        "MCB-" +
        datetime.now().strftime("%Y%m%d%H%M%S")
    )

    with open(
        HISTORY_FILE,
        "a",
        newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow([

            test_id,

            timestamp,

            result["rating"],

            result["mcb_type"],

            result["voltage"],

            result["scenario"],

            round(
                result["test_current"],
                2
            ),

            round(
                result["rms_current"],
                2
            ),

            round(
                result["peak_current"],
                2
            ),

            round(
                result["trip_time"] * 1000,
                2
            ),

            round(
                result["i2t"],
                2
            ),

            round(
                result["power_factor"],
                3
            ),

            result["iec_overall"],

            result["prediction"],

            round(
                result["confidence"],
                2
            )
        ])

    return test_id