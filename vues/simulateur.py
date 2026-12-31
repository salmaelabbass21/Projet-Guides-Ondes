import numpy as np
import streamlit as st
from composants.barre_laterale import NOMS

st.title("Simulateur")
p = st.session_state
st.caption(f"Transition {NOMS[p['profile']].lower()}, à {p['f_GHz']:.2f} GHz")

try:
    from simulation import simulate
    res = simulate(np.array([p["f_GHz"]]), p["r1_mm"], p["r2_mm"],
                   p["length_mm"], p["profile"],
                   n_sections=p["n_sections"])

    def valeur(cle):
        return np.atleast_1d(res[cle])[0]

    if not valeur("valid"):
        st.warning("Modèle monomode non valide pour ces paramètres : "
                   "ne pas interpréter ces résultats.")
    elif valeur("S11_dB") <= -20:
        st.success("Objectif S11 ≤ -20 dB atteint à cette fréquence.")
    else:
        st.error("Objectif S11 ≤ -20 dB non atteint. Essayez une autre "
                 "longueur ou un autre profil.")

    c1, c2 = st.columns(2)
    c1.metric("Réflexion S11", f"{valeur('S11_dB'):.2f} dB", border=True,
              help="Plus la valeur est basse, mieux c'est.")
    c2.metric("Transmission S21", f"{valeur('S21_dB'):.2f} dB", border=True,
              help="Idéalement proche de 0 dB.")
    c1.metric("Puissance réfléchie", f"{100 * valeur('P_ref'):.2f} %",
              border=True)
    c2.metric("Puissance transmise", f"{100 * valeur('P_trans'):.2f} %",
              border=True)
except Exception as erreur:
    st.error(f"Erreur pendant la simulation : {erreur}")
    
st.subheader("Grandeurs modales")

try:
    from physics import (cutoff_frequency, beta, guided_wavelength,
                         impedance_te, is_monimode)

    f = p["f_GHz"] * 1e9  # Hz

    def colonne(r_mm):
        r = r_mm * 1e-3  # m
        fc = f"{cutoff_frequency(r) / 1e9:.2f} GHz"
        if f <= cutoff_frequency(r):
            return [fc, "—", "—", "—", "Évanescent (sous la coupure)"]
        regime = "Monomode" if is_monimode(f, r) else "Multimode"
        return [fc,
                f"{beta(f, r):.2f} rad/m",
                f"{guided_wavelength(f, r) * 1000:.2f} mm",
                f"{impedance_te(f, r):.1f} Ω",
                regime]

    st.table({
        "Grandeur": ["Fréquence de coupure TE11", "Constante de phase β",
                     "Longueur d'onde guidée", "Impédance modale TE",
                     "Régime de propagation"],
        "Guide 1": colonne(p["r1_mm"]),
        "Guide 2": colonne(p["r2_mm"]),
    })
except Exception as erreur:
    st.error(f"Grandeurs modales indisponibles : {erreur}")