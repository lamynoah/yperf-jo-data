import plotly.express as px
import streamlit as st

from style import GENDER_COLORS, inject_css
from utils import load_data, load_medals_dedup, render_filters

st.set_page_config(page_title="YPerf - JO 2028", layout="wide")
inject_css()

st.title("YPerf — Performances olympiques & JO 2028")
st.caption(
    "Application de data storytelling : exploration des performances passees "
    "par pays, sport et genre, et projections pour Los Angeles 2028."
)

df = load_data()
filtered = render_filters(df)
medals_dedup = load_medals_dedup(filtered)

if filtered.empty:
    st.warning("Aucune donnee pour cette combinaison de filtres.")
    st.stop()

row1 = st.columns(4)
row1[0].metric("Medailles", f"{len(medals_dedup):,}")
row1[1].metric("Athletes uniques", f"{filtered['player_id'].nunique():,}")
row1[2].metric("Pays", f"{filtered['NOC'].nunique()}")
row1[3].metric("Sports", f"{filtered['Sport'].nunique()}")

row2 = st.columns(3)
row2[0].metric("Editions", f"{filtered['Year'].nunique()}")
row2[1].metric("Epreuves distinctes", f"{filtered['Event'].nunique():,}")
row2[2].metric("Periode couverte", f"{filtered['Year'].min()} - {filtered['Year'].max()}")

st.divider()

c1, c2 = st.columns([2, 1])

with c1:
    part = filtered.groupby("Year")["player_id"].nunique().reset_index()
    part.columns = ["Annee", "Athletes"]
    fig = px.area(part, x="Annee", y="Athletes", title="Evolution du nombre de participants")
    st.plotly_chart(fig, use_container_width=True)

with c2:
    gender = filtered.groupby("Sex")["player_id"].nunique().reset_index()
    gender.columns = ["Genre", "Athletes"]
    fig = px.pie(
        gender, names="Genre", values="Athletes", title="Repartition H / F (participants)",
        color="Genre", color_discrete_map=GENDER_COLORS,
    )
    st.plotly_chart(fig, use_container_width=True)

gy = filtered.groupby(["Year", "Sex"])["player_id"].nunique().unstack(fill_value=0)
for sex in ["Male", "Female"]:
    if sex not in gy.columns:
        gy[sex] = 0
gy["Pct_F"] = gy["Female"] / (gy["Female"] + gy["Male"]) * 100
fig = px.area(
    gy.reset_index(), x="Year", y="Pct_F",
    title="Evolution de la part de femmes parmi les participants",
    labels={"Year": "Annee", "Pct_F": "% de femmes"},
)
st.plotly_chart(fig, use_container_width=True)

top10 = (
    medals_dedup.groupby("NOC").size().sort_values(ascending=False).head(10).reset_index()
)
top10.columns = ["NOC", "Medailles"]
fig = px.bar(
    top10.sort_values("Medailles"),
    x="Medailles",
    y="NOC",
    orientation="h",
    title="Top 10 pays par nombre de medailles",
)
st.plotly_chart(fig, use_container_width=True)

st.info(
    "Utilise le menu a gauche pour naviguer vers **Exploration**, "
    "**Prediction 2028** ou **Trajectoires & Clustering**."
)
