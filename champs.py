"""Champ électrique transverse du mode TE11 dans un guide circulaire uniforme.

Formules du rapport, section 2.10.3, évaluées en z = 0.
Amplitude normalisée : H0 = -j, pour que le champ soit maximal à la phase 0°.
"""
import numpy as np
import plotly.figure_factory as ff
import plotly.graph_objects as go
from scipy.special import j1, jvp

from physics import X11


def champ_te11(x, y, rayon, phase_deg=0.0):
    """Retourne (Ex, Ey) normalisés ; NaN hors du guide.

    x, y et rayon sont dans la même unité.
    """
    r = np.hypot(x, y)
    phi = np.arctan2(y, x)
    u = X11 * r / rayon  # u = kc * r
    # J1(u)/u tend vers 1/2 au centre du guide
    j1_sur_u = np.divide(j1(u), u, out=np.full(u.shape, 0.5), where=u > 1e-9)
    er = j1_sur_u * np.sin(phi)
    ephi = jvp(1, u) * np.cos(phi)
    # facteur 2 : module égal à 1 au centre à la phase 0°
    a = 2 * np.cos(np.radians(phase_deg))
    ex = a * (er * np.cos(phi) - ephi * np.sin(phi))
    ey = a * (er * np.sin(phi) + ephi * np.cos(phi))
    dehors = r > rayon * (1 + 1e-9)
    return np.where(dehors, np.nan, ex), np.where(dehors, np.nan, ey)


def figure_champ(rayon, phase_deg, etendue):
    """Carte de |E| et flèches dans une section (rayon et etendue en mm)."""
    g = np.linspace(-rayon, rayon, 121)
    x, y = np.meshgrid(g, g)
    ex, ey = champ_te11(x, y, rayon, phase_deg)

    ga = np.linspace(-rayon, rayon, 15)
    xa, ya = np.meshgrid(ga, ga)
    exa, eya = champ_te11(xa, ya, rayon, phase_deg)
    ok = np.isfinite(exa) & (np.hypot(exa, eya) > 0.02)

    fig = go.Figure(go.Heatmap(
        x=g, y=g, z=np.hypot(ex, ey), zmin=0, zmax=1, colorscale="Viridis",
        colorbar=dict(title="|E| (norm.)"), hoverinfo="skip"))
    if ok.any():
        echelle = 0.11 * rayon
        fleches = ff.create_quiver(
            xa[ok] - exa[ok] * echelle / 2, ya[ok] - eya[ok] * echelle / 2,
            exa[ok], eya[ok], scale=echelle, arrow_scale=0.35,
            line=dict(color="white", width=1.5))
        fig.add_traces(fleches.data)
    fig.add_shape(type="circle", x0=-rayon, y0=-rayon, x1=rayon, y1=rayon,
                  line=dict(color="#22D3EE", width=3))
    axe = dict(range=[-etendue, etendue], showgrid=False, zeroline=False)
    fig.update_layout(height=420, showlegend=False,
                      margin=dict(l=10, r=10, t=10, b=10),
                      xaxis=dict(title="x (mm)", constrain="domain", **axe),
                      yaxis=dict(title="y (mm)", scaleanchor="x", **axe))
    return fig
