import streamlit as st
import numpy as np
import plotly.graph_objects as go

from conversions import *

ACTIVE_TO_VIEW = {"rect": "Rectangular", "sph": "Spherical", "cyl": "Cylindrical"}
UNIT_SUFFIX = {"Degrees": "deg", "Radians": "rad"}

defaults = {
    "active": "rect", "view_mode": "Rectangular", "unit": "Radians", "_prev_unit": "Radians",
    "x": 0.0, "y": 0.0, "z": 0.0,
    "r": 0.0, "theta_rad": 0.0, "phi_s_rad": 0.0,
    "rho": 0.0, "phi_c_rad": 0.0, "z_c": 0.0,
}
for k, v in defaults.items():
    st.session_state.setdefault(k, v)

def mark(name):
    st.session_state.active = name
    st.session_state.view_mode = ACTIVE_TO_VIEW[name]

def angle_disp_to_rad(v, unit):
    return np.radians(v) if unit == "Degrees" else v

def angle_rad_to_disp(v, unit):
    return np.degrees(v) if unit == "Degrees" else v

def on_unit_change():
    new_unit, old_unit = st.session_state.unit, st.session_state._prev_unit
    if new_unit == old_unit:
        return
    for base in ["theta", "phi_s", "phi_c"]:
        old_key, new_key = f"{base}_{UNIT_SUFFIX[old_unit]}", f"{base}_{UNIT_SUFFIX[new_unit]}"
        if old_key in st.session_state:
            rad_val = angle_disp_to_rad(st.session_state[old_key], old_unit)
            st.session_state[new_key] = angle_rad_to_disp(rad_val, new_unit)
    st.session_state._prev_unit = new_unit

def coord_input(label, key, active, mark_active, computed_value=None):
    if not active:
        st.session_state[key] = computed_value
    return st.number_input(label, key=key, on_change=mark, args=(mark_active,))

def angle_input(label, base_key, active, mark_active, computed_rad=None):
    unit = st.session_state.unit
    widget_key = f"{base_key}_{UNIT_SUFFIX[unit]}"
    disp_label = f"{label} ({'°' if unit == 'Degrees' else 'rad'})"
    if not active:
        st.session_state[widget_key] = angle_rad_to_disp(computed_rad, unit)
    raw = st.number_input(disp_label, key=widget_key, on_change=mark, args=(mark_active,))
    return angle_disp_to_rad(raw, unit)

active = st.session_state.active

# Resolve px, py, pz from whichever group is currently active, using values already in session_state
if active == "rect":
    px, py, pz = st.session_state.x, st.session_state.y, st.session_state.z
elif active == "sph":
    px, py, pz = spherical_to_rectangular(st.session_state.r, st.session_state.theta_rad, st.session_state.phi_s_rad)
else:
    px, py, pz = cylindrical_to_rectangular(st.session_state.rho, st.session_state.phi_c_rad, st.session_state.z_c)

r_disp, theta_disp, phi_s_disp = rectangular_to_spherical(px, py, pz)
rho_disp, phi_c_disp, z_c_disp = rectangular_to_cylindrical(px, py, pz)

with st.sidebar:
    st.segmented_control("Angle Unit", ["Radians", "Degrees"], key="unit", on_change=on_unit_change)

    st.subheader("Rectangular")
    rect_active = active == "rect"
    x = coord_input("x", "x", rect_active, "rect", px)
    y = coord_input("y", "y", rect_active, "rect", py)
    z = coord_input("z", "z", rect_active, "rect", pz)

    st.subheader("Spherical")
    sph_active = active == "sph"
    r = coord_input("r", "r", sph_active, "sph", r_disp)
    theta = angle_input("θ", "theta", sph_active, "sph", theta_disp)
    phi_s = angle_input("φ", "phi_s", sph_active, "sph", phi_s_disp)

    st.subheader("Cylindrical")
    cyl_active = active == "cyl"
    rho = coord_input("ρ", "rho", cyl_active, "cyl", rho_disp)
    phi_c = angle_input("φ", "phi_c", cyl_active, "cyl", phi_c_disp)
    z_c = coord_input("z", "z_c", cyl_active, "cyl", z_c_disp)


def draw_rect_frame(fig, extent):
    """Simple XYZ axis lines through the origin."""
    axis_pairs = [
        ((-extent, extent), (0, 0), (0, 0), "X"),
        ((0, 0), (-extent, extent), (0, 0), "Y"),
        ((0, 0), (0, 0), (-extent, extent), "Z"),
    ]
    for xr, yr, zr, name in axis_pairs:
        fig.add_trace(go.Scatter3d(
            x=list(xr), y=list(yr), z=list(zr),
            mode="lines",
            line=dict(color="gray", width=3),
            name=f"{name}-axis",
            showlegend=False,
        ))

def draw_spherical_frame(fig, r, n=30):
    """Wireframe sphere of radius r, plus a couple of great-circle rings."""
    if r == 0:
        return
    u = np.linspace(0, 2 * np.pi, n)
    v = np.linspace(0, np.pi, n)
    xs = r * np.outer(np.cos(u), np.sin(v))
    ys = r * np.outer(np.sin(u), np.sin(v))
    zs = r * np.outer(np.ones(n), np.cos(v))

    fig.add_trace(go.Surface(
        x=xs, y=ys, z=zs,
        opacity=0.15,
        showscale=False,
        colorscale=[[0, "royalblue"], [1, "royalblue"]],
        name="sphere",
    ))

    # equator ring for visual reference
    theta = np.linspace(0, 2 * np.pi, n)
    fig.add_trace(go.Scatter3d(
        x=r * np.cos(theta), y=r * np.sin(theta), z=np.zeros(n),
        mode="lines", line=dict(color="royalblue", width=2),
        showlegend=False,
    ))

def draw_cylindrical_frame(fig, rho, z_extent, n=30):
    """Wireframe cylindrical shell of radius rho, spanning +/- z_extent."""
    if rho == 0:
        return
    theta = np.linspace(0, 2 * np.pi, n)
    z_vals = np.linspace(-z_extent, z_extent, 2)
    theta_grid, z_grid = np.meshgrid(theta, z_vals)
    x_grid = rho * np.cos(theta_grid)
    y_grid = rho * np.sin(theta_grid)

    fig.add_trace(go.Surface(
        x=x_grid, y=y_grid, z=z_grid,
        opacity=0.15,
        showscale=False,
        colorscale=[[0, "seagreen"], [1, "seagreen"]],
        name="cylinder",
    ))

    # top and bottom rim circles
    for z0 in (-z_extent, z_extent):
        fig.add_trace(go.Scatter3d(
            x=rho * np.cos(theta), y=rho * np.sin(theta), z=np.full(n, z0),
            mode="lines", line=dict(color="seagreen", width=2),
            showlegend=False,
        ))

def build_viewer(px, py, pz, view_mode):
    fig = go.Figure()

    extent = max(abs(px), abs(py), abs(pz), 1) * 1.5

    draw_rect_frame(fig, extent)

    if view_mode == "Spherical":
        r = np.sqrt(px**2 + py**2 + pz**2)
        draw_spherical_frame(fig, r)
    elif view_mode == "Cylindrical":
        rho = np.sqrt(px**2 + py**2)
        draw_cylindrical_frame(fig, rho, extent)

    # the point itself, always shown regardless of view mode
    fig.add_trace(go.Scatter3d(
        x=[px], y=[py], z=[pz],
        mode="markers+text",
        marker=dict(size=6, color="crimson"),
        text=["P"],
        textposition="top center",
        name="Point",
    ))

    fig.update_layout(
        scene=dict(
            xaxis=dict(range=[-extent, extent]),
            yaxis=dict(range=[-extent, extent]),
            zaxis=dict(range=[-extent, extent]),
            aspectmode="cube",
        ),
        margin=dict(l=0, r=0, t=0, b=0),
        showlegend=False,
        height=750,
    )
    return fig

view_mode = st.segmented_control(
    "View as",
    options=["Rectangular", "Spherical", "Cylindrical"],
    key="view_mode",
)

fig = build_viewer(px, py, pz, view_mode)
st.plotly_chart(fig, use_container_width=True)