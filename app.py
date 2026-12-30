import streamlit as st
from composants.barre_laterale import afficher_barre_laterale

st.set_page_config(page_title="Adaptation de guides circulaires", layout="wide")

# Paramètres communs à toutes les pages
afficher_barre_laterale()

# Navigation
page = st.navigation([
    st.Page("vues/accueil.py", title="Accueil", default=True),
    st.Page("vues/simulateur.py", title="Simulateur"),
    st.Page("vues/graphiques.py", title="Graphiques"),
    st.Page("vues/vue_3d.py", title="Vue 3D"),
    st.Page("vues/optimisation.py", title="Optimisation"),
    st.Page("vues/documentation.py", title="Documentation"),
])
page.run()