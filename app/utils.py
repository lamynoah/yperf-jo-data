import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "src" / "data"
sys.path.append(str(ROOT / "src" / "models"))

from noc_filters import EXCLUDED_NOC  # noqa: E402

MEDAL_ORDER = ["No medal", "Bronze", "Silver", "Gold"]


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "olympics_cleaned.csv")
    df["Medal"] = pd.Categorical(df["Medal"], categories=MEDAL_ORDER, ordered=True)
    return df


@st.cache_data
def load_medals_dedup(df: pd.DataFrame) -> pd.DataFrame:
    medals = df[df["Medal"] != "No medal"]
    return medals.drop_duplicates(subset=["Year", "NOC", "Event", "Medal"])


@st.cache_data
def load_predictions_2028() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "predictions_medailles_2028.csv")


@st.cache_data
def load_rf_metrics() -> dict:
    import json

    with open(DATA_DIR / "rf_model_metrics.json", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_clusters() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "clusters_pays_trajectoire.csv")


@st.cache_data
def load_trajectoires() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "trajectoire_medailles_pays.csv")


def render_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Filtres globaux (annee, sport, genre, pays) affiches dans la sidebar.

    Utilise des cles de session_state fixes afin que les filtres restent
    coherents lorsque l'utilisateur navigue entre les pages de l'app.
    """
    st.sidebar.header("Filtres")

    year_min, year_max = int(df["Year"].min()), int(df["Year"].max())
    year_range = st.sidebar.slider(
        "Periode", year_min, year_max, (year_min, year_max), step=1, key="f_years"
    )

    sports = sorted(df["Sport"].unique())
    sport_sel = st.sidebar.multiselect("Sport", sports, default=[], key="f_sports")

    sex_sel = st.sidebar.radio("Genre", ["Tous", "Male", "Female"], key="f_sex")

    nocs = sorted(df["NOC"].unique())
    noc_sel = st.sidebar.multiselect("Pays (NOC)", nocs, default=[], key="f_nocs")

    exclude_defunct = st.sidebar.checkbox(
        "Exclure pays disparus / bannis",
        value=False,
        help="Retire les entites comme URS, GDR, RUS, ROC... (voir noc_filters.py)",
        key="f_exclude_defunct",
    )

    out = df[df["Year"].between(*year_range)]
    if sport_sel:
        out = out[out["Sport"].isin(sport_sel)]
    if sex_sel != "Tous":
        out = out[out["Sex"] == sex_sel]
    if noc_sel:
        out = out[out["NOC"].isin(noc_sel)]
    if exclude_defunct:
        out = out[~out["NOC"].isin(EXCLUDED_NOC)]

    return out
