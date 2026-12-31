import streamlit as st
from champs import figure_champ
from composants.barre_laterale import NOMS
from physics import cutoff_frequency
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
f = p["f_GHz"] * 1e9
etendue = 1.05 * max(p["r1_mm"], p["r2_mm"])  # même échelle pour les deux
st.write(f"Champ électrique transverse à f = {p['f_GHz']:g} GHz, "
         f"phase = {p['phase_deg']}°.")
for colonne, numero in zip(st.columns(2), (1, 2)):
    rayon = p[f"r{numero}_mm"]
    with colonne:
        st.markdown(f"**Guide {numero}** (R = {rayon:g} mm)")
        if f <= cutoff_frequency(rayon * 1e-3):
            st.warning("Sous la coupure TE11 : pas de propagation.")
        else:
            st.plotly_chart(figure_champ(rayon, p["phase_deg"], etendue),
                            key=f"champ_{numero}")
st.caption("Guides uniformes seulement, amplitude normalisée. Le champ "
           "s'annule à 90° et 270° : c'est l'oscillation dans le temps. "
           "Ce n'est pas le champ dans la transition.")