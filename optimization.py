"""Optimisation minimax des raccordements circulaires (modèle ABCD monomode).

Compatible avec vues/optimisation.py. Les rayons et longueurs sont en mm,
les fréquences en GHz. Les coefficients S sont normalisés en puissance.
"""
from __future__ import annotations

import numpy as np
from scipy.constants import c, mu_0
from scipy.optimize import minimize_scalar, brentq
from physics import cutoff_frequency, cutoff_tm01
from transitions import linear_transition, exponential_transition, cosine_transition

PROFILES = {"lineaire": linear_transition, "exponentiel": exponential_transition,
            "cosinus": cosine_transition}
ALL_PROFILES = ("brusque", *PROFILES)


def _db(amplitude):
    with np.errstate(divide="ignore"):
        return 20 * np.log10(amplitude)


def simulate_fast(f_GHz, r1_mm, r2_mm, length_mm, profile, n_sections=100):
    """Même modèle que simulation.simulate, vectorisé sur la fréquence.

    Les profils et coupures proviennent des modules de la personne 2.
    Les fréquences hors régime monomode retournent NaN et valid=False.
    L'ordre de multiplication ABCD et la normalisation sont conservés.
    """
    F = np.atleast_1d(np.asarray(f_GHz, dtype=float))
    if F.ndim != 1 or F.size == 0 or not np.all(np.isfinite(F)):
        raise ValueError("Fréquences finies sur un axe non vide requises.")
    r1, r2, L = np.asarray([r1_mm, r2_mm, length_mm], dtype=float) * 1e-3
    if not np.all(np.isfinite([r1, r2, L])) or min(r1, r2) <= 0:
        raise ValueError("Rayons positifs et dimensions finies requis.")
    if not isinstance(n_sections, (int, np.integer)) or n_sections < 1:
        raise ValueError("Nombre de sections entier positif requis.")
    profile = profile.strip().lower().replace("é", "e")
    if profile == "exponentielle":
        profile = "exponentiel"
    if profile not in ALL_PROFILES or L < 0 or (profile != "brusque" and L <= 0):
        raise ValueError("Profil ou longueur invalide.")
    fc1, fc2 = cutoff_frequency(r1), cutoff_frequency(r2)
    upper = min(cutoff_tm01(r1), cutoff_tm01(r2))
    valid = (F * 1e9 > max(fc1, fc2)) & (F * 1e9 < upper)
    s11 = np.full(F.shape, complex(np.nan, np.nan))
    s21 = s11.copy()
    f = F[valid] * 1e9
    if f.size:
        k = 2 * np.pi * f / c
        omega_mu = 2 * np.pi * f * mu_0
        z1 = omega_mu / (k * np.sqrt(1 - (fc1 / f)**2))
        z2 = omega_mu / (k * np.sqrt(1 - (fc2 / f)**2))
        if profile == "brusque":
            s11[valid] = (z2 - z1) / (z2 + z1)
            s21[valid] = 2 * np.sqrt(z1 * z2) / (z1 + z2)
        else:
            dz = L / n_sections
            radii = PROFILES[profile]((np.arange(n_sections) + .5) * dz, r1, r2, L)
            # fc(R)*R est constant pour le mode TE11.
            fc = (fc1 * r1 / radii)[:, None]
            beta = k[None, :] * np.sqrt(1 - (fc / f[None, :])**2)
            z = omega_mu[None, :] / beta
            theta = beta * dz
            cos, sin = np.cos(theta), 1j * np.sin(theta)
            # Quatre coefficients d'une matrice par fréquence.
            A = np.ones(f.size, complex)
            D = A.copy()
            B = np.zeros(f.size, complex)
            C = B.copy()
            for a, b, q in zip(cos, sin * z, sin / z):
                A, B, C, D = A*a + B*q, A*b + B*a, C*a + D*q, C*b + D*a
            den = A*z2 + B + C*z1*z2 + D*z1
            s11[valid] = (A*z2 + B - C*z1*z2 - D*z1) / den
            s21[valid] = 2 * np.sqrt(z1*z2) / den
    with np.errstate(divide="ignore", invalid="ignore"):
        s22 = -np.conj(s11) * s21 / np.conj(s21)
    return {"f_GHz": F, "S11": s11, "S21": s21, "S12": s21.copy(), "S22": s22,
            "S11_dB": _db(np.abs(s11)), "S21_dB": _db(np.abs(s21)),
            "P_ref": np.abs(s11)**2, "P_trans": np.abs(s21)**2, "valid": valid}


def metrics(f, r1, r2, L, profile, n_sections=100):
    """Critères sur toute la grille; aucune fréquence invalide n'est ignorée."""
    res = simulate_fast(f, r1, r2, L, profile, n_sections)
    if not np.all(res["valid"]):
        raise ValueError("Bande non monomode pour les rayons choisis.")
    idx = int(np.argmax(res["P_ref"]))
    return {"J": float(abs(res["S11"][idx])),
            "worst_S11_dB": float(res["S11_dB"][idx]),
            "min_S21_dB": float(np.min(res["S21_dB"])),
            "max_P_ref_pct": float(100 * res["P_ref"][idx]),
            "min_P_trans_pct": float(100 * np.min(res["P_trans"])),
            "worst_f_GHz": float(res["f_GHz"][idx]),
            "energy_error": float(np.max(np.abs(res["P_ref"] + res["P_trans"] - 1)))}


def optimize_transition(r1_mm, r2_mm, fmin_GHz, fmax_GHz, Lmin_mm, Lmax_mm,
                        *, target_dB=-20.0, grid_step_mm=0.5):
    """Cherche le minimum du pire |S11| et la solution compacte.

    Balayage global (101 fréquences, 100 sections), affinage de tous les
    minima locaux détectés (501 fréquences, 400 sections), validation
    finale sur 1001 fréquences et 400 sections. Ce n'est pas une preuve
    d'optimalité continue. L est arrondi à 0,01 mm et revalidé.
    La jonction brusque, de longueur physique nulle, sert de référence et
    reste candidate si elle est déjà suffisamment adaptée.
    """
    vals = np.asarray([r1_mm, r2_mm, fmin_GHz, fmax_GHz, Lmin_mm, Lmax_mm,
                       target_dB, grid_step_mm], float)
    if not np.all(np.isfinite(vals)) or min(r1_mm, r2_mm, fmin_GHz, Lmin_mm, grid_step_mm) <= 0:
        raise ValueError("Paramètres positifs et finis requis (hors seuil dB).")
    if fmax_GHz <= fmin_GHz or Lmax_mm < Lmin_mm or target_dB >= 0:
        raise ValueError("Bornes ou seuil invalides.")
    r1, r2 = r1_mm, r2_mm
    F = np.linspace(fmin_GHz, fmax_GHz, 101)
    fine = np.linspace(fmin_GHz, fmax_GHz, 501)
    check = np.linspace(fmin_GHz, fmax_GHz, 1001)
    threshold = 10**(target_dB/20)
    grid = np.linspace(Lmin_mm, Lmax_mm, max(1, int(np.ceil((Lmax_mm-Lmin_mm)/grid_step_mm)))+1)
    grid = np.unique(grid)
    baseline = metrics(check, r1, r2, 0, "brusque", 400)
    best_by_profile = [{"profile": "brusque", "length_mm": 0.0, **baseline}]
    compact_by_profile = []
    if baseline["J"] <= threshold * (1 + 1e-12):
        compact_by_profile.append(best_by_profile[0].copy())

    def result(p, L):
        return {"profile": p, "length_mm": float(L),
                **metrics(check, r1, r2, L, p, 400)}

    def rounded(L):
        return float(np.clip(np.round(L, 2), Lmin_mm, Lmax_mm))

    if r1 == r2:
        for p in PROFILES:
            rec = result(p, Lmin_mm)
            best_by_profile.append(rec)
            compact_by_profile.append(rec.copy())
    else:
        for p in PROFILES:
            def obj(L, f=F, n=100):
                return metrics(f, r1, r2, L, p, n)["J"]
            y = np.array([obj(L) for L in grid])
            # Les deux bornes restent candidates; tous les minima détectés
            # sont affinés, sans hypothèse d'unimodalité globale.
            candidates = [result(p, grid[0]), result(p, grid[-1])]
            for i in range(1, len(grid)-1):
                if y[i] <= y[i-1] and y[i] <= y[i+1]:
                    local = minimize_scalar(lambda L: obj(L, fine, 400),
                                            bounds=(grid[i-1], grid[i+1]),
                                            method="bounded", options={"xatol": 1e-4})
                    # Vérifier la longueur arrondie ainsi que ses voisines.
                    for L in [local.x-.01, local.x, local.x+.01]:
                        candidates.append(result(p, rounded(L)))
            best_by_profile.append(min(candidates, key=lambda x: (x["J"], x["length_mm"])))

            # Recherche du premier passage sous le seuil. Une grille de
            # balayage ne peut exclure mathématiquement une poche très étroite.
            def g(L):
                return obj(L, check, 400) - threshold
            # Inclure les minima affinés pour détecter une poche qui aurait
            # été franchie entre deux points du balayage.
            nodes = np.unique(np.r_[grid, [a["length_mm"] for a in candidates]])
            first = None
            left, gl = float(nodes[0]), g(nodes[0])
            if gl <= 0:
                first = left
            else:
                for right in nodes[1:]:
                    gr = g(right)
                    if gr <= 0:
                        first = brentq(g, left, right, xtol=1e-7)
                        break
                    left, gl = float(right), gr
            if first is not None:
                # Arrondir vers une longueur réalisable; contrôler y compris
                # un éventuel minimum très étroit (non monotone).
                L = min(Lmax_mm, max(Lmin_mm, np.ceil(first*100-1e-9)/100))
                if g(L) <= 0:
                    compact_by_profile.append(result(p, L))
                elif g(first) <= 1e-10:
                    # Rencontre exacte au seuil, pas de garantie à 0,01 mm.
                    for cand in sorted(candidates, key=lambda x: x["length_mm"]):
                        if cand["J"] <= threshold:
                            compact_by_profile.append(cand)
                            break
    best = min(best_by_profile, key=lambda x: (x["J"], x["length_mm"]))
    compact = min(compact_by_profile, key=lambda x: (x["length_mm"], x["J"])) if compact_by_profile else None
    return {"best_profile": best["profile"], "best_length_mm": best["length_mm"],
            "worst_S11_dB": best["worst_S11_dB"], "min_S21_dB": best["min_S21_dB"],
            "target_met": bool(best["J"] <= threshold), "best": best, "baseline": baseline,
            "compact": compact, "best_by_profile": best_by_profile,
            "compact_by_profile": compact_by_profile, "target_dB": target_dB,
            "n_f_validation": len(check), "n_sections_validation": 400,
            "grid_step_mm": grid_step_mm}


if __name__ == "__main__":
    from pprint import pprint
    pprint(optimize_transition(10, 11, 9.5, 10, 5, 100))
