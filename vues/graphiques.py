import numpy as np
import plotly.graph_objects as go
import streamlit as st
from composants.barre_laterale import NOMS

st.title("Graphiques")

try:
    from simulation import simulate  # moteur de la personne 2
except ImportError:
    st.warning("Moteur de simulation non intégré : les graphiques "
               "apparaîtront après l'ajout de simulation.py.")
    st.stop()

p = st.session_state
F = np.linspace(9.5, 10.0, 101)  # bande étudiée


@st.cache_data(show_spinner="Calcul en cours...")
def lancer(r1, r2, longueur, profil, n):
    return simulate(F, r1, r2, longueur, profil, n_sections=n)


def calculer(profil=None, r2=None, longueur=None):
    """Simule sur la bande ; les points non valides sont masqués."""
    res = lancer(p["r1_mm"],
                 p["r2_mm"] if r2 is None else r2,
                 p["length_mm"] if longueur is None else longueur,
                 profil or p["profile"], p["n_sections"])
    cles = ["S11_dB", "S21_dB", "P_ref", "P_trans"]
    return {c: np.where(res["valid"], res[c], np.nan) for c in cles}

def tracer(x, courbes, titre_x, titre_y, seuil=False, marqueur=None):
    fig = go.Figure()
    for nom, y in courbes.items():
        fig.add_scatter(x=x, y=y, name=nom, mode="lines",
                        line=dict(width=2.5))
    if seuil:
        fig.add_hline(y=-20, line_dash="dash", line_color="#F87171",
                      annotation_text="Objectif -20 dB")
    if marqueur is not None:
        fig.add_vline(x=marqueur, line_dash="dot", line_color="gray")
    fig.update_layout(
        height=420, hovermode="x unified",
        xaxis_title=titre_x, yaxis_title=titre_y,
        legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0),
        margin=dict(l=10, r=10, t=40, b=10))
    fig.update_yaxes(hoverformat=".2f")
    st.plotly_chart(fig)

def tracer_f(courbes, titre_y, seuil=False):
    tracer(F, courbes, "Fréquence (GHz)", titre_y, seuil, p["f_GHz"])


onglets = st.tabs(["S11 et S21", "Puissances", "Profils",
                   "Rayon R2", "Longueur"])
try:
    res = calculer()

    with onglets[0]:
        gauche, droite = st.columns(2)
        with gauche:
            st.markdown("**Réflexion S11**")
            tracer_f({"S11": res["S11_dB"]}, "S11 (dB)", seuil=True)
        with droite:
            st.markdown("**Transmission S21**")
            tracer_f({"S21": res["S21_dB"]}, "S21 (dB)")
        st.caption("La ligne verticale indique la fréquence choisie.")

    with onglets[1]:
        tracer_f({"Réfléchie": 100 * res["P_ref"],
                  "Transmise": 100 * res["P_trans"]}, "Puissance (%)")

    with onglets[2]:
        tracer_f({nom: calculer(profil=cle)["S11_dB"]
                  for cle, nom in NOMS.items()}, "S11 (dB)", seuil=True)

    with onglets[3]:
        rayons = np.linspace(10.0, 11.25, 26)
        pires = [np.max(calculer(r2=r)["S11_dB"]) for r in rayons]
        tracer(rayons, {"Pire S11": pires}, "R2 (mm)",
               "S11 maximal sur la bande (dB)", seuil=True)

    with onglets[4]:
        if p["profile"] == "brusque":
            st.info("La longueur n'agit pas sur la transition brusque.")
        else:
            longueurs = np.linspace(5, 100, 96)
            pires = [np.max(calculer(longueur=L)["S11_dB"])
                     for L in longueurs]
            tracer(longueurs, {"Pire S11": pires}, "Longueur (mm)",
                   "S11 maximal sur la bande (dB)",
                   seuil=True, marqueur=p["length_mm"])
except Exception as erreur:
    st.error(f"Erreur pendant la simulation : {erreur}")


# ----- Export -----
import pandas as pd

st.subheader("Export des résultats")
try:
    donnees = calculer()  # paramètres actuels de la barre latérale
    tableau = pd.DataFrame({"f_GHz": F, **donnees})
    st.download_button(
        "Télécharger le CSV",
        tableau.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
        file_name=f"resultats_{p['profile']}.csv",
        mime="text/csv",
    )
except Exception as erreur:
    st.error(f"Export impossible : {erreur}")

st.caption("Pour enregistrer un graphique en PNG, survolez-le puis cliquez "
           "sur l'icône appareil photo.")