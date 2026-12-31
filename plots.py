import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from simulation import (
    abrupt_simulation,
    progressive_simulation
)

from transitions import (
    linear_transition,
    exponential_transition,
    cosine_transition
)


R1 = 10e-3
R2 = 11e-3
L = 50e-3

# Bande de frequences
frequencies = np.linspace(9.5e9, 10e9, 101)

profiles = {
    "Brusque": None,
    "Lineaire": linear_transition,
    "Exponentielle": exponential_transition,
    "Cosinus": cosine_transition
}

colors = {
    "Brusque": "red",
    "Lineaire": "blue",
    "Exponentielle": "green",
    "Cosinus": "purple"
}

results = {}

# Simulation frequentielle
for name, profile in profiles.items():

    S11_values = []
    S21_values = []

    for f in frequencies:

        if profile is None:
            S11, S21 = abrupt_simulation(f, R1, R2)

        else:
            S11, S21 = progressive_simulation(
                f, R1, R2, L, profile
            )

        S11_values.append(20 * np.log10(abs(S11)))
        S21_values.append(20 * np.log10(abs(S21)))

    results[name] = {
        "S11": S11_values,
        "S21": S21_values
    }


# Graphique S11
plt.figure(figsize=(10, 6))

for name in results:
    plt.plot(
        frequencies / 1e9,
        results[name]["S11"],
        label=name,
        color=colors[name],
        linewidth=2
    )

plt.xlabel("Fréquence (GHz)")
plt.ylabel("S11 (dB)")
plt.title("Coefficient de réflexion S11 - Mode TE11")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig("S11_comparaison.png", dpi=300)
plt.close()


# Graphique S21
plt.figure(figsize=(10, 6))

for name in results:
    plt.plot(
        frequencies / 1e9,
        results[name]["S21"],
        label=name,
        color=colors[name],
        linewidth=2
    )

plt.xlabel("Fréquence (GHz)")
plt.ylabel("S21 (dB)")
plt.title("Coefficient de transmission S21 - Mode TE11")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig("S21_comparaison.png", dpi=300)
plt.close()

print("Simulation terminee avec succes !")
print("Les deux graphiques sont enregistres.")


# Exportation des resultats en CSV

data = []
for name in results:
    for i, f in enumerate(frequencies):
        s11_db = results[name]["S11"][i]
        s21_db = results[name]["S21"][i]

        p_ref = 10 ** (s11_db / 10)
        p_trans = 10 ** (s21_db / 10)

        data.append({
            "Frequence_GHz": f / 1e9,
            "Transition": name,
            "S11_dB": s11_db,
            "S21_dB": s21_db,
            "Puissance_reflechie_pct": p_ref * 100,
            "Puissance_transmise_pct": p_trans * 100,
            "Bilan_energetique": p_ref + p_trans
        })

df = pd.DataFrame(data)

df.to_csv(
    "resultats_simulation.csv",
    index=False,
    sep=";",
    decimal=",",
    encoding="utf-8-sig"
)

print("Exportation CSV reussie !")
print("Nombre de lignes :", len(df))
print(df.head())