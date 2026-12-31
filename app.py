import streamlit as st
from composants.barre_laterale import afficher_barre_laterale

st.set_page_config(page_title="Adaptation de guides circulaires",
                   page_icon=":material/sensors:", layout="wide")

page = st.navigation({
    "Projet": [
        st.Page("vues/accueil.py", title="Accueil",
                icon=":material/home:", default=True),
        st.Page("vues/documentation.py", title="Documentation",
                icon=":material/menu_book:"),
    ],
    "Étude": [
        st.Page("vues/simulateur.py", title="Simulateur",
                icon=":material/tune:"),
        st.Page("vues/graphiques.py", title="Graphiques",
                icon=":material/show_chart:"),
        st.Page("vues/vue_3d.py", title="Vue 3D",
                icon=":material/view_in_ar:"),
        st.Page("vues/optimisation.py", title="Optimisation",
                icon=":material/auto_fix_high:"),
    ],
})

afficher_barre_laterale()
page.run()