from simulation import simulate
import numpy as np

frequencies = np.array([9.5, 9.75, 10])

profiles = [
    "brusque",
    "lineaire",
    "exponentiel",
    "cosinus"
]

for profile in profiles:

    result = simulate(
        frequencies,
        10,
        11,
        50,
        profile
    )

    print("\nTransition :", profile)
    print("Frequences :", result["f_GHz"])
    print("S11 (dB) :", result["S11_dB"])
    print("S21 (dB) :", result["S21_dB"])
    print("Regime valide :", result["valid"])

    bilan = result["P_ref"] + result["P_trans"]

    print("Bilan energetique :", bilan)

    assert np.all(result["valid"])
    assert np.allclose(bilan, 1, atol=1e-8, rtol=0)

print("\nTous les profils sont testes avec succes !")