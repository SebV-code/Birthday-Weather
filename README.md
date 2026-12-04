# Météo de ma naissance

Une petite application Streamlit en français : saisissez votre date de naissance au format JJ/MM/AAAA, choisissez votre lieu en touchant la carte et découvrez les conditions météo estimées ce jour-là.

**Démo :** https://portfolio.vatinel.fr/birthday-weather/

## Lancer localement

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Tests de la logique météo : `python -m unittest -v`.

L'interface est entièrement écrite en Python avec Streamlit et Folium, sans JavaScript personnalisé. L'appel HTTP utilise la bibliothèque standard Python. Données de réanalyse [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api), modèle ERA5 depuis 1940, en heure locale Europe/Paris. Résolution spatiale d'environ 25 km ; données historiques estimées, **pas** une observation exacte à la maternité. Les cinq derniers jours sont exclus à cause du délai de publication ERA5. Le code météo quotidien indique le phénomène le plus marqué de la journée. Fond de carte © OpenStreetMap contributors.
