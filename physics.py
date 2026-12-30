import numpy as np
from scipy.constants import c, mu_0
from scipy.special import jnp_zeros


def cutoff_frequency(radius):
    x11 = jnp_zeros(1, 1)[0]
    fc = (x11 * c) / (2 * np.pi * radius)
    return fc
def wavelength(f):
    return c / f


def beta(f, radius):
    fc = cutoff_frequency(radius)

    if f <= fc:
        return np.nan

    return (2 * np.pi * f / c) * np.sqrt(1 - (fc / f)**2)


def guided_wavelength(f, radius):
    return (2 * np.pi) / beta(f, radius)


def impedance_te(f, radius):
    return (2 * np.pi * f * mu_0) / beta(f, radius)

if __name__ == "__main__":
    R1 = 10e-3
    R2 = 11e-3

    fc1 = cutoff_frequency(R1)
    fc2 = cutoff_frequency(R2)

    print("Guide 1 :", fc1 / 1e9, "GHz")
    print("Guide 2 :", fc2 / 1e9, "GHz")
    f = 9.75e9
    print("Longueur onde vide :", wavelength(f) * 1000, "mm")

    print("Beta 1 :", beta(f, R1), "rad/m")
    print("Beta 2 :", beta(f, R2), "rad/m")

    print("Lambda g1 :", guided_wavelength(f, R1) * 1000, "mm")
    print("Lambda g2 :", guided_wavelength(f, R2) * 1000, "mm")

    print("Z1 :", impedance_te(f, R1), "Ohms")
    print("Z2 :", impedance_te(f, R2), "Ohms")