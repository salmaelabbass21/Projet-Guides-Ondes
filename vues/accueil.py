import plotly.graph_objects as go
import streamlit as st

# À remplacer par vos informations
UNIVERSITE = "ENSA Tanger"
PROFESSEUR = "EL MAMOUNI Anass"
EQUIPE = [
    ("ISBAI MOHAMED", "Étude théorique"),
    ("EL ABBASS SALMA", "Modélisation et simulation"),
    ("HAMADI MERYEM", "Optimisation et analyse"),
    ("AGOURI SOUHAIL", "Application Web et intégration"),
]


def schema_guides(r1, r2):
    """Coupe longitudinale des deux guides (illustration seulement)."""
    z = [-30, 0, 30, 60]      # positions en mm
    r = [r1, r1, r2, r2]      # rayons en mm
    fig = go.Figure()
    for signe in (1, -1):     # paroi du haut puis du bas
        fig.add_scatter(x=z, y=[signe * v for v in r], mode="lines",
                        line=dict(color="#22D3EE", width=4))
    fig.add_hline(y=0, line_dash="dash", line_color="gray")
    fig.add_annotation(x=-15, y=0, yshift=15, showarrow=False,
                       text=f"Guide 1 : R1 = {r1:g} mm")
    fig.add_annotation(x=45, y=0, yshift=15, showarrow=False,
                       text=f"Guide 2 : R2 = {r2:g} mm")
    fig.add_annotation(x=15, y=0, yshift=-15, showarrow=False,
                       text="Transition")
    fig.update_layout(height=320, showlegend=False,
                      xaxis_title="z (mm)", yaxis_title="r (mm)",
                      margin=dict(l=10, r=10, t=10, b=10))
    fig.update_yaxes(scaleanchor="x", scaleratio=1)  # même échelle
    return fig


st.title("Adaptation entre deux guides d'ondes circulaires")
st.write(f"Mini-projet 4, filière GSR, {UNIVERSITE}. Encadrant : {PROFESSEUR}.")

st.plotly_chart(schema_guides(st.session_state["r1_mm"],
                              st.session_state["r2_mm"]))
st.caption("Schéma géométrique avec une transition linéaire de 30 mm. "
           "Ce n'est pas une simulation électromagnétique.")

gauche, droite = st.columns(2)
with gauche:
    st.subheader("Contexte scientifique")
    st.write("Les guides d'ondes transportent des signaux hyperfréquences, "
             "par exemple dans les radars et les liaisons satellites. "
             "Un changement de rayon crée une discontinuité qui réfléchit "
             "une partie de la puissance.")
with droite:
    st.subheader("Objectifs")
    st.markdown("""
- Comparer les transitions brusques et progressives.
- Étudier l'influence des rayons sur la transmission.
- Optimiser la géométrie de la transition.
- Visualiser les résultats de façon interactive.
""")

st.subheader("Cahier des charges")
st.markdown("""
| Paramètre | Valeur |
|---|---|
| Rayons | R1 = 10 mm, R2 = 11 mm |
| Bande | 9,5 à 10 GHz (centre 9,75 GHz) |
| Mode | TE11, polarisation fixée |
| Guides | Concentriques, air, conducteur parfait |
| Objectif provisoire | S11 ≤ -20 dB sur la bande, à confirmer |
""")

st.subheader("Équipe")
for colonne, (nom, role) in zip(st.columns(4), EQUIPE):
    with colonne.container(border=True):
        st.markdown(f"**{nom}**")
        st.caption(role)