"""Étude paramétrique : influence de la longueur, du profil et de R2."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from simulation import simulate

F = np.linspace(9.5, 10.0, 501)  # bande étudiée (GHz)
R1 = 10.0                        # mm
PROFILS = ["lineaire", "exponentiel", "cosinus"]


def pire_s11(r2, longueur, profil):
    """Plus grand S11 (dB) sur la bande."""
    return float(np.max(simulate(F, R1, r2, longueur, profil)["S11_dB"]))


def etudier(nom, valeurs, calcul, xlabel):
    """Calcule les trois profils, puis enregistre un CSV et un graphique."""
    tableau = pd.DataFrame({nom: valeurs})
    for profil in PROFILS:
        tableau[profil] = [calcul(v, profil) for v in valeurs]
    tableau.to_csv(f"etude_{nom}.csv", index=False, sep=";", decimal=",",
                   encoding="utf-8-sig")

    plt.figure(figsize=(10, 6))
    for profil in PROFILS:
        plt.plot(valeurs, tableau[profil], label=profil)
    plt.axhline(-20, color="orange", linestyle="--", label="-20 dB")
    plt.xlabel(xlabel)
    plt.ylabel("Pire S11 sur la bande (dB)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"etude_{nom}.png", dpi=200)
    plt.close()
    return tableau


if __name__ == "__main__":
    # 1) Influence de la longueur (R2 = 11 mm)
    t = etudier("longueur", np.arange(5.0, 101.0, 1.0),
                lambda L, p: pire_s11(11.0, L, p), "Longueur (mm)")
    for p in PROFILS:
        ok = t[t[p] <= -20]
        meilleur = t.loc[t[p].idxmin()]
        print(f"{p} : -20 dB dès {ok['longueur'].iloc[0]:g} mm ; "
              f"minimum {meilleur[p]:.2f} dB à {meilleur['longueur']:g} mm")

    # 2) Influence du rayon de sortie (L = 30 mm)
    t = etudier("r2", np.round(np.arange(10.1, 11.41, 0.1), 1),
                lambda r2, p: pire_s11(r2, 30.0, p), "R2 (mm)")
    print(t.round(2).to_string(index=False))