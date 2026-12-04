"""Quel temps faisait-il le jour de votre naissance ?"""

import calendar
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

cutoff = latest_available()
months = ("Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août",
          "Septembre", "Octobre", "Novembre", "Décembre")
fields = st.columns(3)
year = fields[0].selectbox("Année de naissance", range(cutoff.year, EARLIEST.year - 1, -1),
                           index=cutoff.year - 1990)
month = fields[1].selectbox("Mois de naissance", range(1, (cutoff.month if year == cutoff.year else 12) + 1),
                            format_func=lambda value: months[value - 1])
last_day = calendar.monthrange(year, month)[1]
if year == cutoff.year and month == cutoff.month:
    last_day = min(last_day, cutoff.day)
day = fields[2].selectbox("Jour de naissance", range(1, last_day + 1))
birthday = date(year, month, day)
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
