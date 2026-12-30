import numpy as np
from scipy.constants import c
from scipy.special import jnp_zeros


def cutoff_frequency(radius):
    x11 = jnp_zeros(1, 1)[0]
    fc = (x11 * c) / (2 * np.pi * radius)
    return fc


if __name__ == "__main__":
    R1 = 10e-3
    R2 = 11e-3

    fc1 = cutoff_frequency(R1)
    fc2 = cutoff_frequency(R2)

    print("Guide 1 :", fc1 / 1e9, "GHz")
    print("Guide 2 :", fc2 / 1e9, "GHz")