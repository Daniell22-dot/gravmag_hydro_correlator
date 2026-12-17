import math


def line_azimuth_deg(x1: float, y1: float, x2: float, y2: float) -> float:
    """Returns undirected strike azimuth in [0, 180) degrees clockwise from North."""
    angle = math.degrees(math.atan2(x2 - x1, y2 - y1)) % 180.0
    return angle


def azimuth_difference_deg(az1: float, az2: float) -> float:
    """Smallest undirected angle difference between two lineaments in [0, 90]."""
    diff = abs((az1 % 180.0) - (az2 % 180.0))
    return min(diff, 180.0 - diff)
