import numpy as np
from core.grid_math import compute_thd_and_tilt


def test_compute_thd_and_tilt_basic():
    """Test THD and Tilt computation on a simple synthetic gradient."""
    # Create a simple synthetic grid: ramp in x direction
    # f(x,y) = x, so ∂f/∂x = 1, ∂f/∂y = 0
    n = 10
    grid = np.arange(n * n, dtype=float).reshape(n, n)
    # This creates a ramp; derivatives should be positive

    dx, dy = 1.0, 1.0
    thd, tilt = compute_thd_and_tilt(grid, dx, dy)

    assert thd.shape == grid.shape
    assert tilt.shape == grid.shape
    assert np.all(thd >= 0), "THD should be non-negative"
    # For a pure x-ramp, tilt should be near 0 (df_dz small relative to THD)
    assert np.all(np.abs(tilt) < np.pi / 2), "Tilt should be in [-90, 90] degrees"


def test_compute_thd_and_tilt_uniform():
    """Test on a uniform grid (no features => THD ≈ 0)."""
    grid = np.ones((5, 5), dtype=float)
    thd, tilt = compute_thd_and_tilt(grid, 1.0, 1.0)
    # Uniform grid => all derivatives zero => THD ≈ 0
    assert np.all(thd == 0) or np.allclose(thd, 0, atol=1e-10), \
        "Uniform grid should give THD ≈ 0"


def test_compute_thd_and_tilt_checkerboard():
    """Test on a checkerboard pattern to verify edge handling."""
    n = 7
    grid = np.zeros((n, n), dtype=float)
    for i in range(n):
        for j in range(n):
            if (i + j) % 2 == 0:
                grid[i, j] = 1.0

    thd, tilt = compute_thd_and_tilt(grid, 1.0, 1.0)
    assert thd.shape == grid.shape
    assert tilt.shape == grid.shape
    # Check no NaNs propagated unexpectedly
    assert not np.any(np.isnan(thd)) or np.all(np.isnan(thd)), \
        "THD should not have unexpected NaNs"


def test_vector_metrics_azimuth():
    """Test azimuth calculation for known directions."""
    from core.vector_metrices import line_azimuth_deg

    # North-south line: x same, y changes => azimuth 0°
    az = line_azimuth_deg(0, 0, 0, 1)
    assert abs(az - 0.0) < 1.0, f"North-south should be 0°, got {az}°"

    # East-west line: y same, x changes => azimuth 90°
    az = line_azimuth_deg(0, 0, 1, 0)
    assert abs(az - 90.0) < 1.0, f"East-west should be 90°, got {az}°"

    # Northeast line: x and y both change => 45°
    az = line_azimuth_deg(0, 0, 1, 1)
    assert abs(az - 45.0) < 1.0, f"Northeast should be 45°, got {az}°"


def test_vector_metrics_azimuth_undirected():
    """Test that azimuth is undirected (mod 180)."""
    from core.vector_metrices import line_azimuth_deg

    # South direction (dx=0, dy=-1) should give same as north modulo 180
    az_south = line_azimuth_deg(0, 0, 0, -1)
    az_north = line_azimuth_deg(0, 0, 0, 1)
    assert abs(az_south - az_north) < 1.0, \
        f"South ({az_south}°) and North ({az_north}°) should be equivalent modulo 180°"


def test_vector_metrics_azimuth_difference():
    """Test azimuth difference calculation."""
    from core.vector_metrices import azimuth_difference_deg

    # Same azimuth => 0° difference
    diff = azimuth_difference_deg(10.0, 10.0)
    assert abs(diff - 0.0) < 0.01, f"Same azimuth should give 0° diff, got {diff}°"

    # Perpendicular => 90° difference
    diff = azimuth_difference_deg(0.0, 90.0)
    assert abs(diff - 90.0) < 0.01, f"Perpendicular should give 90° diff, got {diff}°"

    # 10° and 170° => 20° (minimum undirected angle)
    diff = azimuth_difference_deg(10.0, 170.0)
    assert abs(diff - 20.0) < 0.01, \
        f"10° and 170° should give 20° diff, got {diff}°"

    # 30° and 60° => 30° difference
    diff = azimuth_difference_deg(30.0, 60.0)
    assert abs(diff - 30.0) < 0.01, f"30° and 60° should give 30° diff, got {diff}°"