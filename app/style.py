import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# Palette categorielle (ordre fixe, valide colorblind-safe) — utilisee pour
# encoder des donnees (series, categories). Ne pas reordonner par graphique.
CATEGORICAL = [
    "#2a78d6",  # blue
    "#1baf7a",  # aqua
    "#eda100",  # yellow
    "#008300",  # green
    "#4a3aa7",  # violet
    "#e34948",  # red
    "#e87ba4",  # magenta
    "#eb6834",  # orange
]

# Rampe sequentielle (une seule teinte, clair -> fonce) pour les magnitudes
# continues (heatmaps).
SEQUENTIAL_BLUE = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]

# Couleurs de statut (qualitatif : positif / negatif / neutre) — reservees aux
# lectures "bon/mauvais/stable", jamais utilisees comme simple 4e categorie.
STATUS_GOOD = "#0ca30c"
STATUS_CRITICAL = "#d03b3b"
STATUS_NEUTRAL = "#2a78d6"
STATUS_MUTED = "#898781"

# Mapping fixe pour les graphiques ventiles par genre, reutilise partout
# dans l'app pour que "Male"/"Female" gardent toujours la meme couleur.
GENDER_COLORS = {"Male": CATEGORICAL[0], "Female": CATEGORICAL[6]}

INK = "#0b0b0b"
MUTED = "#898781"
GRID = "#e1e0d9"

# Accent de marque (chrome de l'UI : titres, cartes, dividers) — distinct des
# couleurs utilisees pour encoder des donnees dans les graphiques.
ACCENT = "#0f8b8d"

_template = go.layout.Template()
_template.layout = go.Layout(
    font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif", color=INK, size=13),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    colorway=CATEGORICAL,
    xaxis=dict(gridcolor=GRID, linecolor=MUTED, zeroline=False, title_font=dict(color=MUTED)),
    yaxis=dict(gridcolor=GRID, linecolor=MUTED, zeroline=False, title_font=dict(color=MUTED)),
    legend=dict(bgcolor="rgba(0,0,0,0)"),
    margin=dict(t=48, l=10, r=10, b=10),
)
pio.templates["yperf"] = _template
pio.templates.default = "yperf"


def inject_css() -> None:
    """Habillage leger de l'app : accent de marque sur les titres et les
    cartes de metriques, sans surcharger les composants Streamlit natifs."""
    st.markdown(
        f"""
        <style>
        .block-container {{ padding-top: 2.2rem; }}
        h1 {{
            border-bottom: 2px solid {ACCENT};
            padding-bottom: .5rem;
            font-weight: 700;
        }}
        h2, h3 {{ font-weight: 700; }}
        div[data-testid="stMetric"] {{
            background: rgba(15, 139, 141, 0.06);
            border: 1px solid rgba(15, 139, 141, 0.18);
            border-radius: 10px;
            padding: 0.75rem 1rem 0.5rem;
        }}
        div[data-testid="stMetricLabel"] {{ color: {MUTED}; }}
        section[data-testid="stSidebar"] {{ border-right: 1px solid {GRID}; }}
        </style>
        """,
        unsafe_allow_html=True,
    )
