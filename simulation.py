import numpy as np

from physics import impedance_te, beta

from transitions import (
    linear_transition,
    exponential_transition,
    cosine_transition
)


# Simulation de la transition brusque
def abrupt_simulation(f, R1, R2):

    Z1 = impedance_te(f, R1)
    Z2 = impedance_te(f, R2)

    # Coefficient de reflexion
    S11 = (Z2 - Z1) / (Z2 + Z1)

    # Coefficient de transmission normalise
    S21 = (2 * np.sqrt(Z1 * Z2)) / (Z1 + Z2)

    return S11, S21

def progressive_simulation(f, R1, R2, L, profile, N=100):

    if L <= 0 or N < 1:
        raise ValueError("L et N doivent être positifs")

    dz = L / N

    M = np.eye(2, dtype=complex)

    for i in range(N):

        z = (i + 0.5) * dz

        R = profile(z, R1, R2, L)

        Z = impedance_te(f, R)
        b = beta(f, R)

        theta = b * dz

        # Matrice ABCD de chaque section
        Mi = np.array([
            [np.cos(theta), 1j * Z * np.sin(theta)],
            [1j * np.sin(theta) / Z, np.cos(theta)]
        ])

        # Multiplication des matrices
        M = M @ Mi

    A, B = M[0, 0], M[0, 1]
    C, D = M[1, 0], M[1, 1]

    Z1 = impedance_te(f, R1)
    Z2 = impedance_te(f, R2)

    denominator = A * Z2 + B + C * Z1 * Z2 + D * Z1

    S11 = (A * Z2 + B - C * Z1 * Z2 - D * Z1) / denominator

    S21 = 2 * np.sqrt(Z1 * Z2) / denominator

    return S11, S21
# Test de la simulation
from physics import cutoff_frequency, cutoff_tm01


def simulate(f_GHz, r1_mm, r2_mm, length_mm,
             profile, n_sections=100):

    # Conversion des unites
    R1 = r1_mm * 1e-3
    R2 = r2_mm * 1e-3
    L = length_mm * 1e-3

    frequencies = np.atleast_1d(
        np.asarray(f_GHz, dtype=float)
    )

    # Verification des parametres
    if not np.all(np.isfinite([R1, R2, L])):
        raise ValueError("Dimensions invalides")

    if R1 <= 0 or R2 <= 0:
        raise ValueError("Les rayons doivent etre positifs")

    if frequencies.ndim != 1 or frequencies.size == 0:
        raise ValueError("Frequences invalides")

    if not isinstance(n_sections, (int, np.integer)) or n_sections < 1:
        raise ValueError("Nombre de sections invalide")

    # Types de transitions
    profiles = {
        "brusque": None,
        "lineaire": linear_transition,
        "exponentiel": exponential_transition,
        "exponentielle": exponential_transition,
        "cosinus": cosine_transition
    }

    profile = profile.strip().lower().replace("é", "e")

    if profile not in profiles:
        raise ValueError("Profil inconnu")

    if L < 0 or (profile != "brusque" and L == 0):
        raise ValueError("Longueur invalide")

    # Initialisation des resultats
    S11 = np.full(frequencies.size, np.nan, dtype=complex)
    S21 = np.full(frequencies.size, np.nan, dtype=complex)

    # Limites du regime monomode
    f_min = max(cutoff_frequency(R1), cutoff_frequency(R2))
    f_max = min(cutoff_tm01(R1), cutoff_tm01(R2))

    valid = (
        (frequencies * 1e9 > f_min)
        & (frequencies * 1e9 < f_max)
    )

    # Simulation pour chaque frequence
    for i, freq in enumerate(frequencies):

        if not valid[i]:
            continue

        f = freq * 1e9

        if profile == "brusque":
            S11[i], S21[i] = abrupt_simulation(
                f, R1, R2
            )

        else:
            S11[i], S21[i] = progressive_simulation(
                f, R1, R2, L,
                profiles[profile], n_sections
            )

    # Modele reciproque et sans pertes
    S12 = S21.copy()

    with np.errstate(divide="ignore", invalid="ignore"):
        S22 = -np.conj(S11) * S21 / np.conj(S21)

        S11_dB = 20 * np.log10(np.abs(S11))
        S21_dB = 20 * np.log10(np.abs(S21))

    # Calcul des puissances
    P_ref = np.abs(S11)**2
    P_trans = np.abs(S21)**2

    return {
        "f_GHz": frequencies,
        "S11": S11,
        "S21": S21,
        "S12": S12,
        "S22": S22,
        "S11_dB": S11_dB,
        "S21_dB": S21_dB,
        "P_ref": P_ref,
        "P_trans": P_trans,
        "valid": valid
    }
if __name__ == "__main__":

    R1 = 10e-3
    R2 = 11e-3
    f = 9.75e9

    S11, S21 = abrupt_simulation(f, R1, R2)

    # Conversion en decibels
    S11_dB = 20 * np.log10(abs(S11))
    S21_dB = 20 * np.log10(abs(S21))

    # Calcul des puissances
    P_ref = abs(S11)**2
    P_trans = abs(S21)**2

    print("--- Transition brusque ---")

    print("S11 =", S11)
    print("S21 =", S21)

    print("S11 en dB =", S11_dB)
    print("S21 en dB =", S21_dB)

    print("Puissance reflechie =", P_ref * 100, "%")
    print("Puissance transmise =", P_trans * 100, "%")

    print("Bilan energetique =", P_ref + P_trans)
    L = 50e-3

    profiles = {
        "Lineaire": linear_transition,
        "Exponentielle": exponential_transition,
        "Cosinus": cosine_transition
    }

    for name, profile in profiles.items():

        S11, S21 = progressive_simulation(
            f, R1, R2, L, profile
        )

        S11_dB = 20 * np.log10(abs(S11))
        S21_dB = 20 * np.log10(abs(S21))

        P_ref = abs(S11)**2
        P_trans = abs(S21)**2

        print("\n--- Transition", name, "---")

        print("S11 en dB =", S11_dB)
        print("S21 en dB =", S21_dB)

        print("Puissance reflechie =", P_ref * 100, "%")
        print("Puissance transmise =", P_trans * 100, "%")

        print("Bilan energetique =", P_ref + P_trans)