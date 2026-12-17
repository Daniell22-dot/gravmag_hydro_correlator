import math


def line_azimuth_deg(x1: float, y1: float, x2: float, y2: float) -> float:
    """Returns undirected strike azimuth in [0, 180) degrees clockwise from North.

    Parameters
    ----------
    x1, y1 : float
        Coordinates of the first point.
    x2, y2 : float
        Coordinates of the second point.

    Notes
    -----
    The azimuth is computed as ``atan2(x2-x1, y2-y1)``, which gives the angle
    clockwise from true North.  Because strike is undirected, the result is
    reduced modulo 180° so that, e.g., 10° and 190° are treated as equivalent.
    """
    angle = math.degrees(math.atan2(x2 - x1, y2 - y1)) % 180.0
    return angle


def azimuth_difference_deg(az1: float, az2: float) -> float:
    """Smallest undirected angle difference between two lineaments in [0, 90].

    Parameters
    ----------
    az1, az2 : float
        Azimuths in degrees (typically in [0, 180) for undirected strike).

    Returns
    -------
    float
        The acute/obtuse angle difference, always in [0, 90].
    """
    diff = abs((az1 % 180.0) - (az2 % 180.0))
    return min(diff, 180.0 - diff)
