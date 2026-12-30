import streamlit as st
from composants.barre_laterale import NOMS
from visualization import figure_3d, figure_profils

st.title("Vue 3D")
p = st.session_state

brusque = p["profile"] == "brusque"
texte = f"R1 = {p['r1_mm']:g} mm, R2 = {p['r2_mm']:g} mm"
if not brusque:
    texte += f", longueur de transition = {p['length_mm']:g} mm"
st.write(texte)

coupe = st.toggle("Vue en coupe", value=True)
st.plotly_chart(figure_3d(p["r1_mm"], p["r2_mm"], p["length_mm"],
                          p["profile"], coupe))
st.caption("Illustration géométrique : ce n'est pas une simulation "
           "électromagnétique.")

st.subheader("Comparaison des profils")
st.plotly_chart(figure_profils(p["r1_mm"], p["r2_mm"],
                               p["length_mm"], NOMS))

st.subheader("Champs TE11")
st.info("En attente des fonctions de champs de la personne 2.")