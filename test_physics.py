import unittest
import numpy as np
import pandas as pd

from physics import (
    cutoff_frequency,
    cutoff_tm01,
    beta,
    impedance_te
)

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
f = 9.75e9


class TestPhysics(unittest.TestCase):

    # Test 1 : frequences de coupure
    def test_cutoff_frequency(self):
        self.assertAlmostEqual(
            cutoff_frequency(R1) / 1e9, 8.785, places=3
        )
        self.assertAlmostEqual(
            cutoff_frequency(R2) / 1e9, 7.986, places=3
        )

    # Test 2 : regime monomode
    def test_monmode(self):
        for radius in [R1, R2]:
            self.assertLess(cutoff_frequency(radius), 9.5e9)
            self.assertGreater(cutoff_tm01(radius), 10e9)

    # Test 3 : constante de propagation
    def test_beta(self):
        self.assertGreater(beta(f, R1), 0)
        self.assertGreater(beta(f, R2), 0)

    # Test 4 : impedance
    def test_impedance(self):
        self.assertGreater(impedance_te(f, R1), 0)
        self.assertGreater(impedance_te(f, R2), 0)

    # Test 5 : deux guides identiques
    def test_identical_guides(self):
        S11, S21 = abrupt_simulation(f, R1, R1)

        self.assertAlmostEqual(abs(S11), 0, places=8)
        self.assertAlmostEqual(abs(S21), 1, places=8)

    # Test 6 : conservation de l'energie
    def test_energy_conservation(self):
        profiles = [
            linear_transition,
            exponential_transition,
            cosine_transition
        ]

        for profile in profiles:
            S11, S21 = progressive_simulation(
                f, R1, R2, L, profile
            )

            bilan = abs(S11)**2 + abs(S21)**2

            self.assertAlmostEqual(bilan, 1, places=8)

    # Test 7 : verification du fichier CSV
    def test_csv(self):
        df = pd.read_csv(
            "resultats_simulation.csv",
            sep=";",
            decimal=","
        )

        self.assertEqual(len(df), 404)

        self.assertTrue(
            np.allclose(
                df["Bilan_energetique"],
                1,
                atol=1e-8,
                rtol=0
            )
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
