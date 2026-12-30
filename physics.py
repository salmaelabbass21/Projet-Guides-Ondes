import numpy as np
from scipy.constants import c, mu_0
from scipy.special import jnp_zeros, jn_zeros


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
def cutoff_tm01(radius):
    x01 = jn_zeros(0, 1)[0]
    return (x01 * c) / (2 * np.pi * radius)


def cutoff_te21(radius):
    x21 = jnp_zeros(2, 1)[0]
    return (x21 * c) / (2 * np.pi * radius)


def is_monimode(f, radius):
    return cutoff_frequency(radius) < f < cutoff_tm01(radius)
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
    print("\n--- Verification du regime monomode ---")

    print("TM01 Guide 1 :", cutoff_tm01(R1) / 1e9, "GHz")
    print("TM01 Guide 2 :", cutoff_tm01(R2) / 1e9, "GHz")

    print("TE21 Guide 1 :", cutoff_te21(R1) / 1e9, "GHz")
    print("TE21 Guide 2 :", cutoff_te21(R2) / 1e9, "GHz")

    for freq in [9.5e9, 9.75e9, 10e9]:
        print("Frequence :", freq / 1e9, "GHz")
        print("Guide 1 monomode :", is_monimode(freq, R1))
        print("Guide 2 monomode :", is_monimode(freq, R2))