## Just a provisional version to test

import numpy as np
from simulation import simulate

SEUIL_dB = -20.0


def optimize_transition(r1_mm, r2_mm, fmin_GHz, fmax_GHz, Lmin_mm, Lmax_mm):
    """Cherche la transition la plus courte qui respecte le seuil.
    Si aucune ne le respecte, retourne celle au S11 le plus faible."""
    F = np.linspace(fmin_GHz, fmax_GHz, 21)
    essais = []  # (pire S11, longueur, profil)

    for L in np.arange(Lmin_mm, Lmax_mm + 0.5, 1.0):
        for profil in ["lineaire", "exponentiel", "cosinus"]:
            res = simulate(F, r1_mm, r2_mm, L, profil)
            if np.all(res["valid"]):
                essais.append((np.max(res["S11_dB"]), L, profil))
        if any(s <= SEUIL_dB for s, l, _ in essais if l == L):
            break

    if not essais:
        raise ValueError("Aucune solution en régime monomode")

    bons = [e for e in essais if e[0] <= SEUIL_dB]
    _, L, profil = min(bons or essais)

    # Vérification finale sur une grille plus fine
    res = simulate(np.linspace(fmin_GHz, fmax_GHz, 501),
                   r1_mm, r2_mm, L, profil)
    pire = float(np.max(res["S11_dB"]))

    return {
        "best_profile": profil,
        "best_length_mm": float(L),
        "worst_S11_dB": pire,
        "min_S21_dB": float(np.min(res["S21_dB"])),
        "target_met": pire <= SEUIL_dB,
    }