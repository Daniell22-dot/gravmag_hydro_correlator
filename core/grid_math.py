import numpy as np
from scipy.ndimage import sobel


def compute_thd_and_tilt(grid: np.ndarray, dx: float, dy: float):
    """
    Computes Total Horizontal Derivative (THD) and Tilt Derivative (TDR).
    Vertical derivative uses central-difference finite differencing with
    reflective padding to avoid wrap-around artifacts.
    """
    # Horizontal derivatives via Sobel operator scaled by pixel spacing
    df_dx = sobel(grid, axis=1) / (8.0 * dx)
    df_dy = sobel(grid, axis=0) / (8.0 * dy)
    thd = np.hypot(df_dx, df_dy)

    # Vertical gradient via central differences with edge padding
    padded = np.pad(grid, ((1, 1), (1, 1)), mode="reflect")
    df_dz = (padded[2:, 1:-1] - padded[:-2, 1:-1]) / (2.0 * dx)

    tilt = np.arctan2(df_dz, np.where(thd == 0, 1e-12, thd))
    return thd, tilt
