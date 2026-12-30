import streamlit as st

st.title("Documentation")

st.subheader("Formules principales (mode TE11)")
st.latex(r"f_c = \frac{p'_{11}\,c}{2\pi R}, \qquad p'_{11} \approx 1{,}8412")
st.latex(r"\beta = \sqrt{k_0^2 - \left(\frac{p'_{11}}{R}\right)^2}, "
         r"\qquad k_0 = \frac{2\pi f}{c}")
st.latex(r"\lambda_g = \frac{2\pi}{\beta}")
st.latex(r"Z_{TE} = \frac{\eta_0}{\sqrt{1 - (f_c/f)^2}}")
st.latex(r"S_{11,\mathrm{dB}} = 20\log_{10}|S_{11}|, \qquad "
         r"S_{21,\mathrm{dB}} = 20\log_{10}|S_{21}|")
st.latex(r"|S_{11}|^2 + |S_{21}|^2 = 1 \quad \text{(sans pertes)}")
st.caption("β et Z sont donnés au-dessus de la coupure (f > fc).")

st.subheader("Hypothèses")
st.markdown("""
- Guides concentriques remplis d'air, parois parfaitement conductrices.
- Mode TE11 avec une polarisation fixée.
- Modèle de ligne équivalente monomode.
""")

st.subheader("Limites")
st.markdown("""
- Les modes évanescents aux discontinuités sont négligés.
- Ce n'est pas une solution exacte des équations de Maxwell.
- La vue 3D géométrique n'est pas une simulation électromagnétique.
- Les tolérances de fabrication et les pertes réelles ne sont pas modélisées.
""")