MCB_RATINGS = [
    0.5,
    1,
    2,
    4,
    6,
    10,
    16,
    20,
    25,
    32,
    40,
    50,
    63
]


MCB_TYPES = [
    "B",
    "C",
    "D"
]


MCB_POLES = [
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


def get_mcb_config(rating, mcb_type, poles, voltage):
    """
    Create an MCB configuration dictionary.
    """

    return {
        "rating": rating,
        "type": mcb_type,
        "poles": poles,
        "voltage": voltage
    }