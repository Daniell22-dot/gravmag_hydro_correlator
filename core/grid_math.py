import numpy as np
from scipy.ndimage import sobel


def compute_thd_and_tilt(grid: np.ndarray, dx: float, dy: float):
    """
    Computes Total Horizontal Derivative (THD) and Tilt Derivative (TDR).
    Note: Vertical derivative (dz) uses a finite-difference / upward-continuation
    approximation placeholder; swap in FFT vertical derivative during research phase.
    """
    # Horizontal derivatives via Sobel operator scaled by pixel spacing
    df_dx = sobel(grid, axis=1) / (8.0 * dx)
    df_dy = sobel(grid, axis=0) / (8.0 * dy)
    thd = np.hypot(df_dx, df_dy)

    # First-order vertical gradient approximation (replace with FFT VDR for full accuracy)
    laplacian = (
        np.roll(grid, 1, axis=0)
        + np.roll(grid, -1, axis=0)
        + np.roll(grid, 1, axis=1)
        + np.roll(grid, -1, axis=1)
        - 4.0 * grid
    ) / (dx * dy)
    df_dz = -laplacian * np.sqrt(dx * dy)

    tilt = np.arctan2(df_dz, np.where(thd == 0, 1e-12, thd))
    return thd, tilt
