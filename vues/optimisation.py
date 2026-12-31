import numpy as np
import plotly.graph_objects as go
import streamlit as st
from composants.barre_laterale import NOMS
from composants.cartes import afficher_cartes

st.title("Optimisation")

try:
    from optimization import optimize_transition  # personne 3
    from simulation import simulate               # personne 2
except ImportError as erreur:
    st.warning("Optimisation non intégrée : aucun résultat affiché.")
    st.caption(f"Détail : {erreur}")
    st.button("Lancer l'optimisation", disabled=True)
    st.stop()

p = st.session_state
r1, r2 = p["r1_mm"], p["r2_mm"]
st.write(f"R1 = {r1:g} mm, R2 = {r2:g} mm, bande 9,5 à 10 GHz, "
         "longueur recherchée entre 5 et 100 mm.")

st.info("Critère : la transition la plus courte dont le pire S11 sur la "
        "bande est ≤ -20 dB (profils linéaire, exponentiel et cosinus, "
        "pas de 1 mm). Une transition plus longue peut réfléchir moins. "
        "Si aucune n'atteint l'objectif, celle au pire S11 le plus faible "
        "est retenue.")

if st.button("Lancer l'optimisation", type="primary"):
    try:
        with st.spinner("Optimisation en cours..."):
            res = optimize_transition(r1, r2, 9.5, 10.0, 5.0, 100.0)
        p["optim"] = (r1, r2, res)  # conservé entre les pages
    except Exception as erreur:
        st.error(f"Erreur pendant l'optimisation : {erreur}")

# N'afficher que le résultat qui correspond aux rayons actuels
if "optim" not in p or p["optim"][:2] != (r1, r2):
    st.info("Cliquez sur le bouton pour obtenir un résultat.")
    st.stop()

res = p["optim"][2]
choix = res["compact"] or res["best"]
profil, longueur = choix["profile"], choix["length_mm"]

afficher_cartes({
    "Profil retenu": NOMS.get(profil, profil),
    "Longueur (mm)": "—" if profil == "brusque" else f"{longueur:.2f}",
    "Pire S11 (dB)": f"{choix['worst_S11_dB']:.2f}",
    "S21 minimal (dB)": f"{choix['min_S21_dB']:.2f}",
})

meilleur = res["best"]
st.caption(f"Réflexion la plus faible trouvée : "
           f"{NOMS[meilleur['profile']].lower()}, "
           f"{meilleur['length_mm']:.2f} mm, "
           f"{meilleur['worst_S11_dB']:.2f} dB.")

if res["target_met"]:
    st.success("Objectif provisoire S11 ≤ -20 dB respecté.")
else:
    st.error("Objectif provisoire S11 ≤ -20 dB non respecté.")

def appliquer(profil, longueur):
    st.session_state["profile"] = profil
    if profil != "brusque":
        st.session_state["length_mm"] = float(longueur)


st.button("Appliquer au simulateur", icon=":material/check:",
          on_click=appliquer, args=(profil, longueur))

st.subheader("Avant et après optimisation")
F = np.linspace(9.5, 10.0, 501)
fig = go.Figure()
try:
    for nom, prof in [("Avant (brusque)", "brusque"),
                      ("Après (optimisé)", profil)]:
        sim = simulate(F, r1, r2, longueur, prof,
                       n_sections=p["n_sections"])
        s11 = np.where(sim["valid"], sim["S11_dB"], np.nan)
        fig.add_scatter(x=F, y=s11, name=nom, mode="lines")
    fig.add_hline(y=-20, line_dash="dash", line_color="orange",
                  annotation_text="Objectif provisoire -20 dB")
    fig.update_layout(xaxis_title="Fréquence (GHz)",
                      yaxis_title="S11 (dB)")
    st.plotly_chart(fig)
except Exception as erreur:
    st.error(f"Erreur pendant la simulation : {erreur}")