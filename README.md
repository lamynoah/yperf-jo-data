# projetFileRouge — YPerf

Projet de data storytelling sur les performances olympiques : exploration des Jeux Olympiques passés (participation, médailles, parité H/F), modélisation prédictive du nombre de médailles pour Los Angeles 2028, et analyse des trajectoires de pays par clustering.

## Structure du projet

```text
.
├── app/                        # Application Streamlit
│   ├── app.py                  # Page d'accueil (KPIs, vue d'ensemble)
│   ├── pages/
│   │   ├── 1_Exploration.py
│   │   ├── 2_Prediction_2028.py
│   │   └── 3_Trajectoires_Clustering.py
│   ├── style.py                # Thème / couleurs partagées
│   └── utils.py                # Chargement des données, filtres
├── src/
│   ├── load_data.ipynb          # Nettoyage des données brutes
│   ├── kpi.ipynb                 # Analyse exploratoire / KPIs
│   ├── data/                    # Jeux de données (bruts et générés)
│   └── models/
│       ├── noc_filters.py                # Constantes pays / hôtes
│       ├── random_forest_medals.ipynb    # Modèle prédictif RandomForest
│       └── clustering_trajectories.ipynb # Clustering des trajectoires de pays
└── requirements.txt
```

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

## Utilisation

Lancer l'application Streamlit :

```bash
streamlit run app/app.py
```

Les notebooks (`src/load_data.ipynb`, `src/kpi.ipynb`, `src/models/*.ipynb`) peuvent être exécutés avec Jupyter pour reproduire le nettoyage des données, l'analyse exploratoire et l'entraînement des modèles.
