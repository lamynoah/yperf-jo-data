import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from style import CATEGORICAL, inject_css
from utils import load_predictions_2028, load_rf_metrics

st.set_page_config(page_title="Prediction 2028 - YPerf", layout="wide")
inject_css()
st.title("Prediction du nombre de medailles - JO 2028 (Los Angeles)")
st.caption(
    "Random Forest Regressor entraine sur l'historique 1896-2024. "
    "Modele et code source : `src/models/random_forest_medals.ipynb`."
)

metrics = load_rf_metrics()
pred = load_predictions_2028()

c1, c2, c3 = st.columns(3)
c1.metric("MAE (holdout JO 2024)", f"{metrics['mae']:.2f} medailles")
c2.metric("RMSE (holdout JO 2024)", f"{metrics['rmse']:.2f} medailles")
c3.metric("R²", f"{metrics['r2']:.3f}")
st.caption(
    "Le modele est valide en predisant les JO 2024 a partir des editions "
    "2012/2016/2020, puis reutilise pour projeter 2028."
)

st.divider()

n = st.slider("Nombre de pays a afficher", 5, min(50, len(pred)), 15)
top_n = pred.head(n)

fig = go.Figure()
fig.add_bar(
    name="JO 2024 (reel)", x=top_n["NOC"], y=top_n["medals_2024"], marker_color=CATEGORICAL[0]
)
fig.add_bar(
    name="JO 2028 (predit)",
    x=top_n["NOC"],
    y=top_n["pred_medals_2028"],
    marker_color=CATEGORICAL[7],
)
fig.update_layout(barmode="group", title=f"Top {n} pays - medailles 2024 vs prediction 2028")
st.plotly_chart(fig, use_container_width=True)

c1, c2 = st.columns([1, 1])

with c1:
    st.subheader("Importance des variables")
    imp = pd.Series(metrics["feature_importances"]).sort_values()
    fig = px.bar(imp, orientation="h", labels={"value": "Importance", "index": "Variable"})
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.subheader("Table complete des predictions")
    st.dataframe(
        pred.rename(
            columns={
                "NOC": "Pays",
                "medals_2024": "Medailles 2024",
                "pred_medals_2028": "Prediction 2028",
            }
        ),
        use_container_width=True,
        hide_index=True,
        height=420,
    )

with st.expander("Methodologie et limites"):
    st.markdown(
        """
- Les pays disparus (URS, GDR, TCH...) et les codes transitoires/bannis (RUS, ROC, AIN, IOA...)
  sont exclus de l'entrainement et des predictions — voir `src/models/noc_filters.py`.
- Features utilisees : medailles des 3 editions precedentes, taille de la delegation,
  tendance recente, avantage du pays hote.
- Seuls les pays presents a Paris 2024 avec au moins 3 editions d'historique sont projetes.
- Le modele suppose une participation 2028 comparable a 2024 (pas de boycott, pas de
  changement de programme olympique).
        """
    )
