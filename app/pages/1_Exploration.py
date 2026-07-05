import plotly.express as px
import streamlit as st

from style import CATEGORICAL, GENDER_COLORS, SEQUENTIAL_BLUE, inject_css
from utils import load_data, load_medals_dedup, render_filters

st.set_page_config(page_title="Exploration - YPerf", layout="wide")
inject_css()
st.title("Exploration des performances")

df = load_data()
filtered = render_filters(df)
medals_dedup = load_medals_dedup(filtered)
medals_all = filtered[filtered["Medal"] != "No medal"]

if medals_dedup.empty:
    st.warning("Aucune medaille pour cette combinaison de filtres.")
    st.stop()

top10_noc = (
    medals_dedup.groupby("NOC").size().sort_values(ascending=False).head(10).index.tolist()
)

tab_pays, tab_sports, tab_athletes = st.tabs(["Pays", "Sports", "Athletes"])

with tab_pays:
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Top 10 pays - medailles d'or")
        top_gold = (
            medals_dedup[medals_dedup["Medal"] == "Gold"]
            .groupby("NOC").size().sort_values(ascending=False).head(10).reset_index()
        )
        top_gold.columns = ["NOC", "Or"]
        fig = px.bar(
            top_gold.sort_values("Or"), x="Or", y="NOC", orientation="h",
            color_discrete_sequence=[CATEGORICAL[2]],
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Pays les plus reguliers")
        regularity = (
            medals_dedup.groupby("NOC")["Year"].nunique()
            .sort_values(ascending=False).head(15).reset_index()
        )
        regularity.columns = ["NOC", "Editions avec medaille"]
        fig = px.bar(regularity, x="NOC", y="Editions avec medaille")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Evolution des performances - Top 5 pays")
    top5 = top10_noc[:5]
    evo = (
        medals_dedup[medals_dedup["NOC"].isin(top5)]
        .groupby(["Year", "NOC"]).size().reset_index(name="Medailles")
    )
    fig = px.line(evo, x="Year", y="Medailles", color="NOC", markers=True)
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Domination par decennie - Top 10 pays")
        med_top = medals_dedup[medals_dedup["NOC"].isin(top10_noc)].copy()
        med_top["Decennie"] = (med_top["Year"] // 10 * 10).astype(str) + "s"
        hm = (
            med_top.groupby(["Decennie", "NOC"]).size()
            .unstack(fill_value=0).reindex(columns=top10_noc)
        )
        fig = px.imshow(
            hm.T, labels=dict(x="Decennie", y="Pays", color="Medailles"), aspect="auto",
            color_continuous_scale=SEQUENTIAL_BLUE,
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Pays emergents (1re medaille depuis 2000)")
        before = set(medals_dedup[medals_dedup["Year"] < 2000]["NOC"].unique())
        after = set(medals_dedup[medals_dedup["Year"] >= 2000]["NOC"].unique())
        emerging = sorted(after - before)
        if emerging:
            emerging_df = (
                medals_dedup[medals_dedup["NOC"].isin(emerging)]
                .groupby("NOC").size().sort_values(ascending=False).reset_index()
            )
            emerging_df.columns = ["NOC", "Medailles"]
            fig = px.bar(emerging_df, x="NOC", y="Medailles")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.caption("Aucun nouveau pays medaille sur la periode filtree.")

with tab_sports:
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Top 15 sports - athletes uniques")
        top_sports_part = (
            filtered.groupby("Sport")["player_id"].nunique()
            .sort_values(ascending=False).head(15).reset_index()
        )
        top_sports_part.columns = ["Sport", "Athletes"]
        fig = px.bar(
            top_sports_part.sort_values("Athletes"), x="Athletes", y="Sport", orientation="h",
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Top 15 sports par medailles")
        top_sports_med = (
            medals_dedup.groupby("Sport").size().sort_values(ascending=False).head(15).reset_index()
        )
        top_sports_med.columns = ["Sport", "Medailles"]
        fig = px.bar(
            top_sports_med.sort_values("Medailles"), x="Medailles", y="Sport", orientation="h",
            color_discrete_sequence=[CATEGORICAL[1]],
        )
        st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Heatmap sport x pays (top 10 x top 10)")
        top10_sports = (
            medals_dedup.groupby("Sport").size().sort_values(ascending=False).head(10).index.tolist()
        )
        hm_sport = (
            medals_dedup[medals_dedup["Sport"].isin(top10_sports) & medals_dedup["NOC"].isin(top10_noc)]
            .groupby(["NOC", "Sport"]).size().unstack(fill_value=0)
        )
        for s in top10_sports:
            if s not in hm_sport.columns:
                hm_sport[s] = 0
        hm_sport = hm_sport.reindex(columns=top10_sports).reindex(index=top10_noc)
        fig = px.imshow(
            hm_sport, labels=dict(x="Sport", y="Pays", color="Medailles"), aspect="auto",
            color_continuous_scale=SEQUENTIAL_BLUE,
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Sports les plus competitifs")
        competitivity = (
            medals_dedup.groupby("Sport")["NOC"].nunique()
            .sort_values(ascending=False).head(15).reset_index()
        )
        competitivity.columns = ["Sport", "Pays medailles"]
        fig = px.bar(
            competitivity.sort_values("Pays medailles"), x="Pays medailles", y="Sport",
            orientation="h",
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Evolution du nombre de disciplines olympiques")
    sports_year = filtered.groupby("Year")["Sport"].nunique().reset_index()
    sports_year.columns = ["Annee", "Nb Sports"]
    fig = px.area(sports_year, x="Annee", y="Nb Sports")
    st.plotly_chart(fig, use_container_width=True)

with tab_athletes:
    st.subheader("Top 15 athletes medailles")
    top_ath = (
        medals_all.groupby(["Name", "NOC", "Sex"]).size()
        .sort_values(ascending=False).head(15).reset_index()
    )
    top_ath.columns = ["Athlete", "NOC", "Sexe", "Medailles"]
    top_ath["Label"] = top_ath["Athlete"] + " (" + top_ath["NOC"] + ")"
    fig = px.bar(
        top_ath.sort_values("Medailles"), x="Medailles", y="Label", color="Sexe",
        orientation="h", color_discrete_map=GENDER_COLORS,
        labels={"Label": "Athlete"},
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(
        top_ath[["Athlete", "NOC", "Sexe", "Medailles"]], use_container_width=True, hide_index=True
    )

    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Repartition H / F des medailles")
        gender_med = medals_all.groupby("Sex").size().reset_index(name="Medailles")
        fig = px.pie(
            gender_med, names="Sex", values="Medailles", color="Sex",
            color_discrete_map=GENDER_COLORS,
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Evolution de la part de femmes medaillees")
        gy_medals = medals_all.groupby(["Year", "Sex"]).size().unstack(fill_value=0)
        for sex in ["Male", "Female"]:
            if sex not in gy_medals.columns:
                gy_medals[sex] = 0
        gy_medals["Pct_F"] = gy_medals["Female"] / (gy_medals["Female"] + gy_medals["Male"]) * 100
        fig = px.area(
            gy_medals.reset_index(), x="Year", y="Pct_F",
            labels={"Year": "Annee", "Pct_F": "% de medailles"},
        )
        st.plotly_chart(fig, use_container_width=True)
