import plotly.express as px
import streamlit as st

from style import STATUS_CRITICAL, STATUS_GOOD, STATUS_MUTED, STATUS_NEUTRAL, inject_css
from utils import load_clusters, load_trajectoires

st.set_page_config(page_title="Trajectoires & Clustering - YPerf", layout="wide")
inject_css()
st.title("Trajectoires de performance & clustering des pays")
st.caption(
    "K-Means (k=4) sur la forme de la trajectoire de medailles 1996-2024 "
    "(pente, momentum, volatilite)."
)

clusters = load_clusters()
traj = load_trajectoires()

PROFILE_COLORS = {
    "En progression": STATUS_GOOD,
    "En declin": STATUS_CRITICAL,
    "Puissance etablie": STATUS_NEUTRAL,
    "Marginal / irregulier": STATUS_MUTED,
}

profils = st.multiselect(
    "Profils a afficher", list(PROFILE_COLORS.keys()), default=list(PROFILE_COLORS.keys())
)
view = clusters[clusters["profil"].isin(profils)]

fig = px.scatter(
    view,
    x="slope_rel",
    y="momentum_rel",
    color="profil",
    size="mean_medals",
    hover_name="NOC",
    color_discrete_map=PROFILE_COLORS,
    labels={"slope_rel": "Pente relative", "momentum_rel": "Momentum relatif"},
    title="Profils de trajectoire par pays (taille = niveau moyen de medailles)",
)
fig.add_hline(y=0, line_color="#999")
fig.add_vline(x=0, line_color="#999")
st.plotly_chart(fig, use_container_width=True)

st.divider()

c1, c2 = st.columns([1, 1])

with c1:
    st.subheader("Pays a suivre pour 2028 (cluster 'En progression')")
    watchlist = (
        clusters[clusters["profil"] == "En progression"]
        .sort_values("momentum_rel", ascending=False)
        [["NOC", "mean_medals", "slope_rel", "momentum_rel"]]
        .round(3)
    )
    st.dataframe(watchlist, use_container_width=True, hide_index=True, height=420)

with c2:
    st.subheader("Comparer les trajectoires")
    default_countries = watchlist["NOC"].head(5).tolist() if not watchlist.empty else []
    selected = st.multiselect(
        "Pays a comparer", sorted(traj["NOC"].unique()), default=default_countries
    )
    if selected:
        year_cols = [c for c in traj.columns if c != "NOC"]
        sub = traj[traj["NOC"].isin(selected)].melt(
            id_vars="NOC", value_vars=year_cols, var_name="Annee", value_name="Medailles"
        )
        fig = px.line(sub, x="Annee", y="Medailles", color="NOC", markers=True)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.caption("Selectionne au moins un pays pour afficher sa trajectoire.")

with st.expander("Methodologie et limites"):
    st.markdown(
        """
- Le clustering porte sur la **forme** de la trajectoire (pente, momentum, volatilite,
  normalisees par le niveau moyen), pas sur le volume brut de medailles : un petit pays
  en forte progression relative peut voisiner une grande nation stable.
- Seuls les pays ayant participe a au moins 5 des 8 dernieres editions (1996-2024) sont
  retenus (trajectoire suffisamment renseignee).
- k=4 est choisi pour son interpretabilite (puissance etablie / progression / declin /
  marginal), pas uniquement pour le score de silhouette optimal.
        """
    )
