import streamlit as st
import numpy as np

from conversions import *

unit = st.segmented_control("Angle Unit", ["Radians", "Degrees"], default="Radians", horizontal=True, key="unit")

def angle_input(label, key, on_change_fn, mark_active):
    if st.session_state.unit == "Degrees":
        raw = st.number_unit(f"{label} (°)", key=f"{key}_deg", on_change=on_change_fn, args=(mark_active,))
        return np.radians(raw)  # Convert degrees to radians for internal calculations
    else:
        raw = st.number_unit(f"{label} (rad)", key=f"{key}_rad", on_change=on_change_fn, args=(mark_active,))
        return raw  

if "active" not in st.session_state:
    st.session_state.active = "rect"

def mark(name):
    st.session_state.active = name    

with st.sidebar:
    st.title("Coordinate Input")
    
    st.subheader("Rectangular")
    x = st.number_input("x", key = "x", on_change=mark, args=("rect",))
    y = st.number_input("y", key = "y", on_change=mark, args=("rect",))
    z = st.number_input("z", key = "z", on_change=mark, args=("rect",))
    
    st.subheader("Spherical")
    r = st.number_input("r", key = "r", on_change=mark, args=("sph",))
    theta = angle_input("θ", "theta", mark, "sph")
    phi_s = angle_input("φ", "phi_s", mark, "sph")
    
    st.subheader("Cylindrical")
    rho = st.number_input("ρ", key = "rho", on_change=mark, args=("cyl",))
    phi_c = angle_input("φ", "phi_c", mark, "cyl")
    z_c = st.number_input("z", key = "z_c", on_change=mark, args=("cyl",))
    
# Resolve to rectangular coordinates based on active system    
if st.session_state.active == "rect":
    px, py, pz = x, y, z
elif st.session_state.active == "sph":
    px, py, pz = spherical_to_rectangular(r, theta, phi_s)
else:
    px, py, pz = cylindrical_to_rectangular(rho, phi_c, z_c)
    
# Show values for inactive systems
def format_angle(angle, unit):
    if unit == "Degrees":
        return f"{np.degrees(angle):.4f}°"
    else:
        return f"{angle:.4f} rad"

if st.session_state.active != "sph":
    r_disp, theta_disp, phi_disp = rectangular_to_spherical(px, py, pz)
    st.markdown("**Spherical (computed)**")
    st.metric("r", f"{r_disp:.4f}")
    st.metric("θ", format_angle(theta_disp, unit))
    st.metric("φ", format_angle(phi_disp, unit))

if st.session_state.active != "cyl":
    rho_disp, phi_c_disp, z_disp = rectangular_to_cylindrical(px, py, pz)
    st.markdown("**Cylindrical (computed)**")
    st.metric("ρ", f"{rho_disp:.4f}")
    st.metric("φ", format_angle(phi_c_disp, unit))
    st.metric("z", f"{z_disp:.4f}")

if st.session_state.active != "rect":
    st.markdown("**Rectangular (computed)**")
    st.metric("x", f"{px:.4f}")
    st.metric("y", f"{py:.4f}")
    st.metric("z", f"{pz:.4f}")
    


    