# GravMag Hydro-Structural Correlator

<img width="1024" height="1024" alt="image" src="https://github.com/user-attachments/assets/68b9fe45-ba6f-454f-96a6-83648fce88a4" />


**A QGIS Processing plugin for correlating potential-field edge gradients (gravity & magnetic) with surface drainage networks and mapped structural lineaments.**

![QGIS](https://img.shields.io/badge/QGIS-3.28%2B-589632?style=for-the-badge&logo=qgis&logoColor=green)
![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=yellow)
![License](https://img.shields.io/badge/License-GPLv3-blue?style=for-the-badge)

---

## Overview

Subsurface geological structures—such as buried faults, basement ridges, intrusive contacts, and fracture corridors—frequently exert structural control over surface watershed evolution, stream deflection, and groundwater flow paths. While existing QGIS geophysics plugins focus primarily on grid loading, FFT filtering, or profile plotting, **GravMag Hydro-Structural Correlator** bridges potential-field geophysics and surface geomorphology directly inside the **QGIS Processing Toolbox**.

Built on pure PyQGIS, `NumPy`, `SciPy`, and `GDAL` (requiring zero external `pip` installations), the plugin exposes modular `QgsProcessingAlgorithm` tools that can be executed standalone, chained in the **QGIS Graphical Modeler**, or scripted via `PyQGIS`.

---

## Key Features

* **Potential-Field Edge Enhancement:** Computes Total Horizontal Derivative (THD) and Tilt Derivative (TDR) from Bouguer gravity or Total Magnetic Intensity (TMI) rasters.
* **CRS & Unit Validation:** Enforces projected coordinate reference systems (meters) prior to spatial differentiation to prevent degree-vs-meter scaling errors.
* **Geophysical Lineament Extraction:** Vectorizes gradient maxima ridges and zero-tilt contours into strike-attributed lineaments.
* **Hydro-Structural Correlation:** Evaluates spatial proximity (buffer overlap) and undirected strike-azimuth alignment (\(\Delta\theta \in [0^\circ, 90^\circ]\)) between subsurface gradient lineaments and surface drainage segments or mapped faults.
* **Zero Extra Dependencies:** Runs natively on the Python environment bundled with standard QGIS 3.28+ installations.

---

## Processing Workflow & Algorithms

Once enabled, the plugin registers a **GravMag Hydro-Structural** provider in the Processing Toolbox (`Ctrl+Alt+T`) organized into three sequential stages:

| Stage | Algorithm ID | Display Name | Inputs | Outputs |
| :--- | :--- | :--- | :--- | :--- |
| **1. Pre-Processing** | `gravmag_hydro:potential_field_gradients` | **1. Compute Potential-Field Gradients (THD & Tilt)** | Gravity or TMI Raster (Projected CRS) | `THD` GeoTIFF, `Tilt Derivative` GeoTIFF |
| **2. Feature Extraction** | `gravmag_hydro:extract_gradient_lineaments` | **2. Extract Geophysical Gradient Lineaments** | `THD` or `Tilt` Raster | Vector Lineaments (`LineString`) |
| **3. Correlation** | `gravmag_hydro:correlate_hydro_faults` | **3. Correlate Lineaments with Drainage & Faults** | Geophysical Lineaments, Streams/Faults, Search Buffer (`m`), Max Azimuth Diff (`°`) | Ranked Correlated Zones (`LineString`/`Polygon`) |

---

## Mathematical Formulation

### 1. Total Horizontal Derivative (THD)

Highlights lateral density or magnetization contrasts (steep gradients over vertical contacts and faults):

$$\text{THD}(x, y) = \sqrt{\left(\frac{\partial f}{\partial x}\right)^2 + \left(\frac{\partial f}{\partial y}\right)^2}$$

where $f(x, y)$ is the input potential-field grid (mGal or nT) and $\left(\frac{\partial f}{\partial x}, \frac{\partial f}{\partial y}\right)$ are computed using pixel-scaled Sobel operators.

### 2. Tilt Derivative (TDR)

Normalizes horizontal gradients by the vertical derivative to equalize shallow and deep anomaly amplitudes (zero-crossings approximate source edges):

$$\text{TDR}(x, y) = \tan^{-1}\left(\frac{\partial f / \partial z}{\text{THD}(x, y)}\right)$$

*(Note: The initial MVP uses a spatial Laplacian approximation for $\partial f / \partial z$; FFT-based vertical continuation is planned for v0.2).*

### 3. Undirected Strike Azimuth Difference ($\Delta\theta$)

Evaluates structural parallelism between a geophysical lineament ($\theta_1$) and a drainage or fault segment ($\theta_2$) folded onto $[0^\circ, 180^\circ)$:

$$\Delta\theta = \min\Big(|\theta_1 - \theta_2|,\; 180^\circ - |\theta_1 - \theta_2|\Big) \in [0^\circ, 90^\circ]$$

---

## Installation

### Method 1: Manual Installation (Development / Testing)
1. Clone or download this repository:
   ```bash
   git clone https://github.com/Daniell22-dot/gravmag_hydro_correlator.git
   ```
2. Open **QGIS** and navigate to **Settings → User Profiles → Open Active Profile Folder**.
3. Copy the `gravmag_hydro_correlator/` folder into the `python/plugins/` directory inside your active profile folder.
4. Restart QGIS (or reload using the **Plugin Reloader** plugin).
5. Open **Plugins → Manage and Install Plugins → Installed** and check **GravMag Hydro-Structural Correlator**.

### Method 2: Install from ZIP
1. Compress the `gravmag_hydro_correlator/` directory into `gravmag_hydro_correlator.zip`.
2. In QGIS, open **Plugins → Manage and Install Plugins → Install from ZIP**, select the archive, and click **Install Plugin**.

---

## Quick Start Guide

1. **Prepare Your Data:**
   * Ensure your gravity (Bouguer anomaly) or magnetic (TMI) raster is reprojected into a **projected CRS in meters** (e.g., UTM Zone 37S / `EPSG:32737`).
   * Prepare a drainage network layer (extracted from a DEM via flow accumulation) or mapped structural faults in the same projected CRS.
2. **Compute Potential-Field Gradients:**
   * Open **Processing Toolbox → GravMag Hydro-Structural → Pre-Processing → 1. Compute Potential-Field Gradients (THD & Tilt)**.
   * Select your input grid and run to generate the **THD** and **Tilt Derivative** rasters.
3. **Extract Lineaments & Correlate:**
   * Run **2. Extract Geophysical Gradient Lineaments** on the THD peak ridges or Tilt zero-contours.
   * Run **3. Correlate Lineaments with Drainage & Faults** with a search buffer (e.g., `500 m`) and maximum strike difference (e.g., `15°`) to isolate structurally controlled drainage corridors.

---

## Project Architecture

Computation is strictly decoupled from QGIS UI/Processing wrappers so core math routines remain unit-testable outside QGIS:

```text
gravmag_hydro_correlator/
├── __init__.py                 # QGIS classFactory() entry point
├── metadata.txt                # Plugin Manager metadata & version info
├── plugin.py                   # Registers QgsProcessingProvider in QGIS
├── core/
│   ├── __init__.py
│   ├── grid_math.py            # Pure NumPy/SciPy potential-field derivatives
│   └── vector_metrics.py       # Undirected azimuth & angular difference metrics
└── processing/
    ├── __init__.py
    ├── provider.py             # Processing toolbox provider definition
    ├── alg_gradients.py        # Algorithm 1: THD & Tilt Derivative
    ├── alg_lineaments.py       # Algorithm 2: Ridge / zero-contour vectorization
    └── alg_correlate.py        # Algorithm 3: Spatial & azimuthal correlation
```

---

## Running Unit Tests

Because `core/` depends only on `numpy` and `scipy`, you can test numerical routines directly using `pytest` without launching QGIS:

```bash
pytest tests/
```

---

## Roadmap

* **v0.1.0 (Scaffold):** Plugin skeleton, Processing provider, and Sobel-based THD/Tilt prototype.
* **v0.2.0 (FFT Derivatives):** Implement 2D FFT vertical derivative, upward continuation, and tilt-angle zero-contour extraction (`scipy` morphological thinning).
* **v0.3.0 (Correlation Scoring):** Weighted spatial-azimuthal coincidence scoring, stream deflection/knickpoint detection, and rose-diagram CSV export.
* **v0.4.0 (Database Integration):** Direct GeoPackage & PostGIS schema export for multi-basin geophysical-hydrological cataloging.

---

## Contributing

Contributions, bug reports, and feature suggestions are welcome!

1. Fork the repository and create a feature branch (`git checkout -b feature/fft-vertical-derivative`).
2. Keep all mathematical logic inside `core/` with corresponding unit tests.
3. Submit a Pull Request describing your changes and test dataset results.

---

## License

Distributed under the **GNU General Public License v3.0 (GPLv3)**, in accordance with QGIS plugin licensing requirements. See `LICENSE` for details.
