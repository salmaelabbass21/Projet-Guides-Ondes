"""Étude paramétrique reproductible : python parametric_study.py

Écrit les CSV, graphiques PNG et résultats JSON dans resultats_partie3/.
Ne modifie aucun fichier de simulation ni l'application Streamlit.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from optimization import ALL_PROFILES, metrics, simulate_fast, optimize_transition
from physics import cutoff_frequency, cutoff_tm01

NOMS = {"brusque": "Brusque", "lineaire": "Linéaire",
        "exponentiel": "Exponentielle", "cosinus": "Cosinus"}
COLORS = {"brusque": "#a33a36", "lineaire": "#2462a3",
          "exponentiel": "#19805b", "cosinus": "#7846a3"}
F = np.linspace(9.5, 10, 501)
R1, R2, N = 10.0, 11.0, 100


def csv(rows, path):
    pd.DataFrame(rows).to_csv(path, index=False, sep=";", decimal=",", encoding="utf-8-sig")


def fig():
    return plt.subplots(figsize=(8.6, 4.5), layout="constrained")


def finish(ax, title, xlabel, ylabel, path, threshold=False):
    if threshold:
        ax.axhline(-20, ls="--", color="#555555", lw=1.2, label="Seuil provisoire −20 dB")
    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
    ax.grid(alpha=.24)
    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(fontsize=9, loc="best", framealpha=.95)
    ax.figure.savefig(path, dpi=200)
    plt.close(ax.figure)


def run_study(output_dir="resultats_partie3"):
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False,
                         "axes.spines.right": False, "figure.facecolor": "white",
                         "axes.titlesize": 13, "axes.labelsize": 11})
    references, frequentiel = [], []
    fig2, axs = plt.subplots(1, 2, figsize=(11, 4.4), layout="constrained", sharey=True)
    for L, ax in zip((30, 50), axs):
        for p in ALL_PROFILES:
            res = simulate_fast(F, R1, R2, L, p, N)
            references.append({"profile": p, "length_mm": 0 if p == "brusque" else L,
                               "reference_length_mm": L, **metrics(F, R1, R2, L, p, N)})
            for i, f in enumerate(F):
                frequentiel.append({"profile": p, "reference_length_mm": L, "f_GHz": f,
                                    "S11_dB": res["S11_dB"][i], "S21_dB": res["S21_dB"][i],
                                    "P_ref_pct": 100*res["P_ref"][i], "P_trans_pct": 100*res["P_trans"][i]})
            ax.plot(F, res["S11_dB"], label=NOMS[p], color=COLORS[p], lw=1.9)
        ax.axhline(-20, ls="--", color="#555555", lw=1.2, label="Seuil −20 dB")
        ax.set(title=f"Longueur de référence : {L} mm", xlabel="Fréquence (GHz)")
        ax.grid(alpha=.24)
    axs[0].set_ylabel("S11 (dB)")
    axs[1].legend(fontsize=9, loc="best")
    fig2.savefig(out/"01_profils_frequence.png", dpi=200)
    plt.close(fig2)
    csv(references, out/"references.csv")
    csv(frequentiel, out/"frequences.csv")

    print("Balayage de la longueur...", flush=True)
    lengths = np.arange(5, 100.001, 1)
    length_rows = []
    _, ax = fig()
    for p in ALL_PROFILES:
        ys = []
        for L in lengths:
            m = metrics(F, R1, R2, L, p, N)
            length_rows.append({"profile": p, "length_mm": L, **m})
            ys.append(m["worst_S11_dB"])
        ax.plot(lengths, ys, label=NOMS[p], color=COLORS[p], lw=2)
    ax.set_xlim(5, 100)
    finish(ax, "Influence de la longueur de transition", "Longueur de référence L (mm)",
           "S11 maximal sur la bande (dB)", out/"02_longueur.png", True)
    csv(length_rows, out/"longueurs.csv")

    print("Balayage de R2...", flush=True)
    radii = np.round(np.linspace(9, 12, 121), 3)
    lower = cutoff_frequency(.001)/9.5e9
    upper = cutoff_tm01(.001)/10e9
    radius_rows = []
    _, ax = fig()
    ax.axvspan(9, lower, color="#dedede", alpha=.8, label="Bande non monomode")
    ax.axvspan(upper, 12, color="#dedede", alpha=.8)
    for p in ALL_PROFILES:
        ys = []
        for r in radii:
            if lower < r < upper:
                m = metrics(F, R1, r, 30, p, N)
                val = m["worst_S11_dB"]
                radius_rows.append({"profile": p, "r2_mm": r, "valid": True, **m})
                # À rayons égaux, J=0 idéalement. Les -inf et valeurs
                # numériques résiduelles sont masquées au graphique.
                ys.append(val if r != R1 else np.nan)
            else:
                radius_rows.append({"profile": p, "r2_mm": r, "valid": False})
                ys.append(np.nan)
        # Ne pas tracer une ligne à travers la singularité R2=R1.
        ax.plot(radii, ys, label=NOMS[p], color=COLORS[p], lw=1.8)
    ax.axvline(11, ls=":", color="#222222", label="R2 nominal = 11 mm")
    ax.set_xlim(9, 12)
    finish(ax, "Influence du rayon de sortie à L = 30 mm", "Rayon R2 (mm)",
           "S11 maximal sur la bande (dB)", out/"03_rayon.png", True)
    csv(radius_rows, out/"rayons.csv")

    print("Optimisation minimax et compacte...", flush=True)
    opt = optimize_transition(R1, R2, 9.5, 10, 5, 100)
    csv(opt["best_by_profile"], out/"optima_profils.csv")
    csv(opt["compact_by_profile"], out/"compacts_profils.csv")
    dense = np.linspace(9.5, 10, 2001)
    configs = [("Brusque", "brusque", 0), ("Exponentielle, 30 mm", "exponentiel", 30),
               ("Compacte", opt["compact"]["profile"], opt["compact"]["length_mm"]),
               ("Minimax", opt["best_profile"], opt["best_length_mm"])]
    config_colors = {"Brusque":"#a33a36","Exponentielle, 30 mm":"#2462a3",
                     "Compacte":"#19805b","Minimax":"#7846a3"}
    config_labels = {"Brusque":"Brusque", "Exponentielle, 30 mm":"Exponentielle, 30 mm",
                     "Compacte":f"Compacte : {NOMS[opt['compact']['profile']]} {opt['compact']['length_mm']:g} mm",
                     "Minimax":f"Minimax : {NOMS[opt['best_profile']]} {opt['best_length_mm']:g} mm"}
    _, ax = fig()
    final_rows = []
    for name, p, L in configs:
        res = simulate_fast(dense, R1, R2, L, p, 800)
        final_rows.append({"configuration": name, "profile": p, "length_mm": L,
                           **metrics(dense, R1, R2, L, p, 800)})
        ax.plot(dense, res["S11_dB"], label=config_labels[name], color=config_colors[name], lw=1.9)
    finish(ax, "Avant et après optimisation (validation dense)", "Fréquence (GHz)",
           "S11 (dB)", out/"04_optimisation.png", True)
    csv(final_rows, out/"validation_dense.csv")
    # Transmission : puissance, plus lisible qu'une courbe S21 proche de 0 dB.
    _, ax = fig()
    for name, p, L in configs:
        res = simulate_fast(dense, R1, R2, L, p, 800)
        ax.plot(dense, 100*res["P_trans"], label=config_labels[name], color=config_colors[name], lw=1.8)
    ax.axhline(99, ls="--", color="#555555", label="99 % transmis")
    finish(ax, "Puissance transmise par les configurations retenues", "Fréquence (GHz)",
           "Puissance transmise (%)", out/"05_transmission.png")
    convergence = []
    for name,p,L in configs[2:]:
        for n in [25, 50, 100, 200, 400, 800]:
            convergence.append({"configuration": name, "n_sections": n,
                                **metrics(dense, R1, R2, L, p, n)})
    csv(convergence, out/"convergence.csv")

    # Sensibilité de la solution compacte et de la minimax; un facteur
    # à la fois. Tolérances illustratives (non prescrites).
    sensitivity = []
    for name,p,L in configs[2:]:
        for dr1,dr2,dL in [(0,0,0),(-.1,0,0),(.1,0,0),(0,-.1,0),(0,.1,0),
                          (0,0,-1),(0,0,1)]:
            m = metrics(dense, R1+dr1, R2+dr2, L+dL, p, 400)
            sensitivity.append({"configuration": name, "delta_r1_mm": dr1,
                                "delta_r2_mm": dr2, "delta_L_mm": dL,
                                **m, "target_met": m["J"] <= .1})
    csv(sensitivity, out/"sensibilite.csv")
    # Marge pratique : longueurs nominales de 20 à 25 mm à vérifier
    # sur les 8 coins d'un domaine illustratif de tolérances.
    robust = []
    for Lnom in [20, 21, 22, 23, 24, 25]:
        for dr1 in [-.1, .1]:
            for dr2 in [-.1, .1]:
                for dL in [-1, 1]:
                    m = metrics(dense, R1+dr1, R2+dr2, Lnom+dL, "exponentiel", 400)
                    robust.append({"nominal_L_mm": Lnom, "delta_r1_mm": dr1,
                                   "delta_r2_mm": dr2, "delta_L_mm": dL, **m,
                                   "target_met": m["J"] <= .1})
    csv(robust, out/"coins_tolerances.csv")
    opt["references"] = references
    opt["validation_dense"] = final_rows
    opt["convergence"] = convergence
    opt["sensitivity"] = sensitivity
    opt["robust_corners"] = robust
    opt["radius_interval_mm"] = [float(lower), float(upper)]
    with (out/"resume.json").open("w", encoding="utf-8") as f:
        json.dump(opt, f, ensure_ascii=False, indent=2, allow_nan=False)
    print(f"Résultats écrits dans {out.resolve()}", flush=True)
    return opt


if __name__ == "__main__":
    run_study()
