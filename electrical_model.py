import math


def calculate_reactance(frequency, inductance):
    """
    Calculate inductive reactance XL.

    XL = 2 * pi * f * L
    """
    return 2 * math.pi * frequency * inductance


def calculate_impedance(resistance, reactance):
    """
    Calculate total impedance magnitude.

    Z = sqrt(R^2 + XL^2)
    """
    return math.sqrt(resistance**2 + reactance**2)


def calculate_power_factor(resistance, impedance):
    """
    Calculate power factor.

    PF = R / Z
    """
    if impedance == 0:
        return 0

    return resistance / impedance


def calculate_test_current(rating, multiplier):
    """
    Calculate the simulated test current.
    """
    return rating * multiplier