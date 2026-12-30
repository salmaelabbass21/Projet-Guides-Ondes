import numpy as np
from simulation import simulate
from optimization import optimize_transition

F = np.linspace(9.5, 10.0, 11)
CLES = ["f_GHz", "S11", "S21", "S12", "S22", "S11_dB", "S21_dB",
        "P_ref", "P_trans", "valid"]

for profil in ["brusque", "lineaire", "exponentiel", "cosinus"]:
    res = simulate(F, 10, 11, 30, profil)
    for cle in CLES:
        assert cle in res, f"Clé manquante : {cle}"
        assert np.shape(res[cle]) == F.shape, f"Taille incorrecte : {cle}"
    assert np.all(res["valid"]), f"{profil} : modèle non valide"
    assert np.allclose(res["P_ref"] + res["P_trans"], 1, atol=1e-6), \
        f"{profil} : énergie non conservée"
    assert np.allclose(res["S12"], res["S21"], atol=1e-6), \
        f"{profil} : S12 différent de S21"
    print("OK simulation :", profil)

res = simulate(F, 10, 10, 30, "lineaire")
assert np.allclose(np.abs(res["S11"]), 0, atol=1e-6), "R1 = R2 : S11 non nul"
print("OK cas R1 = R2")

res = optimize_transition(10, 11, 9.5, 10.0, 5, 100)
for cle in ["best_profile", "best_length_mm", "worst_S11_dB",
            "min_S21_dB", "target_met"]:
    assert cle in res, f"Clé manquante : {cle}"
print("OK optimisation :", res)