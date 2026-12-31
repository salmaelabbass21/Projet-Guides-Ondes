import streamlit as st

# Valeurs de départ (ce ne sont pas des valeurs optimales)
DEFAUTS = {"f_GHz": 9.75, "r1_mm": 10.0, "r2_mm": 11.0,
           "length_mm": 30.0, "profile": "lineaire",
           "n_sections": 100, "phase_deg": 0}

NOMS = {"brusque": "Brusque", "lineaire": "Linéaire",
        "exponentiel": "Exponentiel", "cosinus": "Cosinus"}


def reinitialiser():
    for cle, valeur in DEFAUTS.items():
        st.session_state[cle] = valeur


def afficher_barre_laterale():
    for cle, valeur in DEFAUTS.items():
        st.session_state.setdefault(cle, valeur)

    with st.sidebar:
        st.header("Paramètres")
        st.slider("Fréquence (GHz)", 9.5, 10.0, step=0.01, key="f_GHz")
        st.number_input("Rayon R1 (mm)", 9.3, 11.4, step=0.1, key="r1_mm")
        st.number_input("Rayon R2 (mm)", 9.3, 11.4, step=0.1, key="r2_mm")
        st.caption("Limites : 9,3 à 11,4 mm, pour rester monomode "
                   "de 9,5 à 10 GHz.")
        st.selectbox("Type de transition", list(NOMS),
                     format_func=NOMS.get, key="profile")
        st.slider("Longueur (mm)", 5.0, 100.0, step=1.0, key="length_mm",
                  disabled=st.session_state["profile"] == "brusque")
        st.slider("Nombre de sections", 10, 400, step=10, key="n_sections")
        st.slider("Phase du champ (°)", 0, 360, step=5, key="phase_deg")
        st.button("Réinitialiser", on_click=reinitialiser)