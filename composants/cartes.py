import streamlit as st


def afficher_cartes(valeurs):
    """valeurs : dictionnaire {titre: texte à afficher}."""
    colonnes = st.columns(len(valeurs))
    for colonne, (titre, texte) in zip(colonnes, valeurs.items()):
        colonne.metric(titre, texte, border=True)