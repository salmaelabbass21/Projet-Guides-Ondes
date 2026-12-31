"""Tests de la personne 3 : python -m unittest -v test_optimization.py"""
import unittest
import numpy as np
from simulation import simulate
from optimization import ALL_PROFILES, simulate_fast, optimize_transition, metrics


class TestOptimisation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.opt = optimize_transition(10, 11, 9.5, 10, 5, 100)

    def test_equivalence_to_group_engine(self):
        F = np.array([9.5, 9.63, 9.75, 9.91, 10.0])
        for p in ALL_PROFILES:
            for r1,r2,L,n in [(10,11,30,100),(11,10,50,50),(10,10,25,50)]:
                original = simulate(F, r1, r2, L, p, n_sections=n)
                fast = simulate_fast(F, r1, r2, L, p, n)
                self.assertTrue(np.array_equal(original["valid"], fast["valid"]))
                for key in ("S11","S21","S12","S22","P_ref","P_trans"):
                    np.testing.assert_allclose(fast[key], original[key], atol=1e-10, rtol=1e-9)

    def test_reference_values(self):
        expected = {"brusque": -15.16,"lineaire": -27.45,
                    "exponentiel": -27.87,"cosinus": -21.67}
        for p, db in expected.items():
            m = metrics(np.linspace(9.5,10,501),10,11,30,p,100)
            self.assertAlmostEqual(m["worst_S11_dB"],db,delta=.015)
            self.assertLess(m["energy_error"],1e-10)

    def test_invalid_bands(self):
        a = simulate_fast([8,9.75,11],10,11,30,"cosinus")
        self.assertEqual(a["valid"].tolist(), [False,True,False])
        self.assertTrue(np.isnan(a["S11"][0]))
        with self.assertRaises(ValueError):
            optimize_transition(10,12,9.5,10,5,100)

    def test_identical_guides(self):
        result = optimize_transition(10,10,9.5,10,5,100)
        self.assertEqual(result["best_profile"],"brusque")
        self.assertEqual(result["best_length_mm"],0)
        self.assertLess(result["best"]["J"], 1e-12)
        self.assertTrue(result["target_met"])

    def test_optimizer_contract_and_dense_check(self):
        o = self.opt
        for key in ("best_profile","best_length_mm","worst_S11_dB","min_S21_dB","target_met"):
            self.assertIn(key,o)
        self.assertTrue(o["target_met"])
        self.assertIn(o["best_profile"],ALL_PROFILES)
        self.assertLess(o["best"]["J"],o["baseline"]["J"])
        self.assertLessEqual(o["best"]["J"], min(x["J"] for x in o["best_by_profile"]))
        f = np.linspace(9.5,10,2001)
        for x in (o["best"],o["compact"]):
            m = metrics(f,10,11,x["length_mm"],x["profile"],800)
            self.assertLessEqual(m["J"],.1)
            self.assertLess(abs(m["worst_S11_dB"]-x["worst_S11_dB"]),.01)
            # Vérification indépendante sur 11 points avec le moteur original.
            sparse = f[::200]
            orig = simulate(sparse,10,11,x["length_mm"],x["profile"],100)
            fast = simulate_fast(sparse,10,11,x["length_mm"],x["profile"],100)
            np.testing.assert_allclose(fast["S11"],orig["S11"],rtol=1e-9,atol=1e-10)
            np.testing.assert_allclose(orig["P_ref"]+orig["P_trans"],1,atol=1e-9)
        x = o["compact"]
        self.assertGreater(metrics(f,10,11,x["length_mm"]-.01,x["profile"],800)["J"],.1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
