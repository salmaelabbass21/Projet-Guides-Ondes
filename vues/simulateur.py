import numpy as np
import streamlit as st
from composants.cartes import afficher_cartes

st.title("Simulateur")

p = st.session_state  # paramètres de la barre latérale

# Valeurs affichées tant qu'il n'y a pas de résultat
s11 = s21 = p_ref = p_trans = "—"

try:
    from simulation import simulate  # moteur de la personne 2
except ImportError as erreur:
    st.warning("Moteur de simulation non intégré : aucun résultat affiché.")
    st.caption(f"Détail : {erreur}")
else:
    try:
        res = simulate(np.array([p["f_GHz"]]), p["r1_mm"], p["r2_mm"],
                       p["length_mm"], p["profile"],
                       n_sections=p["n_sections"])

        def valeur(cle):
            return np.atleast_1d(res[cle])[0]

        s11 = f"{valeur('S11_dB'):.2f}"
        s21 = f"{valeur('S21_dB'):.2f}"
        p_ref = f"{100 * valeur('P_ref'):.2f} %"
        p_trans = f"{100 * valeur('P_trans'):.2f} %"

        if valeur("valid"):
            st.success("Modèle monomode valide.")
        else:
            st.warning("Modèle monomode non valide pour ces paramètres : "
                       "ne pas interpréter ces résultats.")
    except Exception as erreur:
        st.error(f"Erreur pendant la simulation : {erreur}")

afficher_cartes({"S11 (dB)": s11, "S21 (dB)": s21,
                 "Puissance réfléchie": p_ref,
                 "Puissance transmise": p_trans})

st.subheader("Grandeurs modales")
st.info("En attente des fonctions de la personne 2.")
st.markdown("""
| Grandeur | Guide 1 | Guide 2 |
|---|---|---|
| Fréquence de coupure TE11 | — | — |
| Constante de phase β | — | — |
| Longueur d'onde guidée | — | — |
| Impédance modale TE | — | — |
| Régime de propagation | — | — |
""")