import numpy as np

def rectangular_to_spherical(x, y, z):
    r = np.sqrt(x**2 + y**2 + z**2)
    theta = np.arccos(z / r) if r != 0 else 0
    phi = np.arctan2(y, x)
    return r, theta, phi

def rectangular_to_cylindrical(x, y, z):
    rho = np.sqrt(x**2 + y**2)
    phi = np.arctan2(y, x)
    return rho, phi, z

def spherical_to_rectangular(r, theta, phi):
    x = r * np.sin(theta) * np.cos(phi)
    y = r * np.sin(theta) * np.sin(phi)
    z = r * np.cos(theta)
    return x, y, z

def cylindrical_to_rectangular(rho, phi, z):
    x = rho * np.cos(phi)
    y = rho * np.sin(phi)
    return x, y, z

def spherical_to_cylindrical(r, theta, phi):
    x, y, z = spherical_to_rectangular(r, theta, phi)
    return rectangular_to_cylindrical(x, y, z)

def cylindrical_to_spherical(rho, phi, z):
    x, y, z = cylindrical_to_rectangular(rho, phi, z)
    return rectangular_to_spherical(x, y, z)