import numpy as np
import plotly.graph_objects as go

GUIDE = 20.0  # longueur dessinée de chaque guide (mm)


def profil_rayon(r1, r2, longueur, profil):
    """Retourne z et r(z). Formules PROVISOIRES, pour le dessin seulement :
    à remplacer par la fonction de la personne 2."""
    if profil == "brusque":
        return (np.array([-GUIDE, 0, 0, GUIDE]),
                np.array([r1, r1, r2, r2]))
    t = np.linspace(0, 1, 60)
    if profil == "lineaire":
        r = r1 + (r2 - r1) * t
    elif profil == "exponentiel":
        r = r1 * (r2 / r1) ** t
    elif profil == "cosinus":
        r = r1 + (r2 - r1) * (1 - np.cos(np.pi * t)) / 2
    else:
        raise ValueError(f"Profil inconnu : {profil}")
    z = np.concatenate(([-GUIDE], t * longueur, [longueur + GUIDE]))
    return z, np.concatenate(([r1], r, [r2]))


def figure_3d(r1, r2, longueur, profil, coupe=True):
    z, r = profil_rayon(r1, r2, longueur, profil)
    fin = 1.5 * np.pi if coupe else 2 * np.pi  # coupe : on voit l'intérieur
    theta = np.linspace(0, fin, 60)
    x = np.outer(r, np.cos(theta))
    y = np.outer(r, np.sin(theta))
    hauteur = np.outer(z, np.ones_like(theta))

    fig = go.Figure(go.Surface(
        x=hauteur, y=x, z=y, surfacecolor=np.outer(r, np.ones_like(theta)),
        colorscale=[[0, "#1D4ED8"], [1, "#22D3EE"]], showscale=False,
        hovertemplate="z = %{x:.1f} mm<extra></extra>"))
    fig.update_layout(
        height=550, margin=dict(l=0, r=0, t=0, b=0),
        scene=dict(aspectmode="data",  # proportions réelles
                   xaxis_title="z (mm)", yaxis_title="x (mm)",
                   zaxis_title="y (mm)"))
    return fig


def figure_profils(r1, r2, longueur, noms):
    """Compare r(z) des quatre profils."""
    fig = go.Figure()
    for cle, nom in noms.items():
        z, r = profil_rayon(r1, r2, longueur, cle)
        fig.add_scatter(x=z, y=r, name=nom, mode="lines")
    fig.update_layout(xaxis_title="z (mm)", yaxis_title="Rayon (mm)")
    return fig