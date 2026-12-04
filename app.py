"""Quel temps faisait-il le jour de votre naissance ?"""

from datetime import date

import folium
import streamlit as st
from streamlit_folium import st_folium

from weather import EARLIEST, describe, get_weather, latest_available

st.set_page_config(page_title="Météo de ma naissance", page_icon="☀️", layout="centered")
st.title("☀️ La météo de votre naissance")
st.write("Cliquez sur votre lieu de naissance sur la carte, puis choisissez votre date de naissance.")

if "place" not in st.session_state:
    st.session_state.place = None

map_view = folium.Map(location=[46.6, 2.2], zoom_start=5, min_zoom=4,
                      max_bounds=True, tiles="OpenStreetMap", control_scale=True)
map_view.fit_bounds([[41.2, -5.3], [51.1, 9.6]])
if st.session_state.place:
    folium.Marker([st.session_state.place["lat"], st.session_state.place["lng"]],
                  tooltip="Lieu choisi").add_to(map_view)
clicked = st_folium(map_view, height=440, width=None, key="birth_map",
                    returned_objects=["last_clicked"])
if clicked and clicked.get("last_clicked"):
    point = clicked["last_clicked"]
    st.session_state.place = {"lat": round(point["lat"], 5), "lng": round(point["lng"], 5)}

if st.session_state.place:
    p = st.session_state.place
    st.caption(f"📍 Point choisi : {p['lat']:.4f}° N, {p['lng']:.4f}° E (cliquez ailleurs pour changer)")
else:
    st.info("Choisissez un point sur la carte pour commencer.")

year = st.selectbox("Année de naissance", range(latest_available().year, EARLIEST.year - 1, -1),
                    index=latest_available().year - 1990)
birthday = st.date_input("Jour et mois de naissance", value=date(year, 1, 1),
                         min_value=date(year, 1, 1), max_value=min(date(year, 12, 31), latest_available()),
                         format="DD/MM/YYYY", key=f"birthday_{year}")
if st.button("Voir la météo de ce jour", type="primary", disabled=not st.session_state.place):
    try:
        p = st.session_state.place
        with st.spinner("Recherche dans les archives météo…"):
            data = get_weather(p["lat"], p["lng"], birthday)
    except (ValueError, RuntimeError) as exc:
        st.error(str(exc))
    else:
        st.subheader(f"Le {birthday.strftime('%d/%m/%Y')}")
        st.success(describe(data["weather_code"]))
        cols = st.columns(2)
        cols[0].metric("🌡️ Température minimale", f"{data['temperature_2m_min']} °C" if data['temperature_2m_min'] is not None else "—")
        cols[1].metric("🌡️ Température maximale", f"{data['temperature_2m_max']} °C" if data['temperature_2m_max'] is not None else "—")
        cols = st.columns(3)
        cols[0].metric("🌧️ Précipitations", f"{data['precipitation_sum']} mm" if data['precipitation_sum'] is not None else "—")
        cols[1].metric("❄️ Neige", f"{data['snowfall_sum']} cm" if data['snowfall_sum'] is not None else "—")
        cols[2].metric("💨 Vent maximal", f"{data['wind_speed_10m_max']} km/h" if data['wind_speed_10m_max'] is not None else "—")
        st.caption("Code météo : phénomène le plus marqué de la journée, pas forcément le temps à l'heure de naissance.")

st.divider()
st.caption("Données de réanalyse ERA5 via Open-Meteo (depuis 1940, résolution ~25 km). "
           "Ce sont des estimations historiques, pas un relevé exact de la maternité. "
           "La carte utilise © OpenStreetMap contributors.")
