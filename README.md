# Coordinate Plotter

A web app for converting between rectangular, spherical, and cylindrical coordinate systems, with a live 3D visualization of the point in space.

**Live app:** [coordinate-plotter-chaitanya.streamlit.app](https://coordinate-plotter-chaitanya.streamlit.app/)

## Overview

The app is split into two parts:

- **Input panel (left/sidebar):** Enter a point in *any one* of the three coordinate systems — rectangular (x, y, z), spherical (r, θ, φ), or cylindrical (ρ, φ, z). The other two systems update automatically and are shown as read-only, computed values.
- **3D viewer (right):** Plots the point in an interactive 3D scene. A toggle lets you switch the reference frame overlay between rectangular axes, a spherical wireframe, or a cylindrical shell.

Angle inputs (θ, φ) support both **radians** and **degrees** via a unit toggle, defaulting to radians.

## Features

- Reactive, single-source-of-truth conversion — editing any one coordinate system instantly recalculates the other two
- Radians/degrees toggle for angle inputs, with live conversion of the active value
- Interactive Plotly 3D viewer with rotation, zoom, and pan
- Viewer automatically syncs to whichever coordinate system is currently being edited
- Wireframe overlays (sphere / cylinder) to visually contextualize spherical and cylindrical coordinates

## Tech Stack

- [Streamlit](https://streamlit.io/) — UI and app framework
- [Plotly](https://plotly.com/python/) — interactive 3D visualization
- [NumPy](https://numpy.org/) — coordinate conversion math

## Project Structure

```
.
├── app.py              # Streamlit UI, input/viewer layout, state management
├── conversions.py       # Coordinate conversion functions (rectangular ↔ spherical ↔ cylindrical)
└── requirements.txt      # Python dependencies
```

## Running Locally

1. Clone the repository:
   ```bash
   git clone https://github.com/ChaitanyaSuyog/coordinate-system-visualizer.git
   cd coordinate-system-visualizer
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the app:
   ```bash
   streamlit run app.py
   ```

4. Open the local URL shown in your terminal (typically `http://localhost:8501`).

## Coordinate Conventions

- **Spherical:** r (radial distance), θ (polar angle from the +z axis), φ (azimuthal angle from the +x axis)
- **Cylindrical:** ρ (radial distance in the xy-plane), φ (azimuthal angle from the +x axis), z (height)

## Deployment

Deployed on [Streamlit Community Cloud](https://streamlit.io/cloud), which auto-redeploys on every push to `main`.

## Acknowledgements

Built as part of a small project idea given by Prof. Hrishikesh Sonalikar as part of the coursework for ECE/EEE/INSTR F212 - Electromagnetic Theory.
