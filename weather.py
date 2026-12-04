"""Open-Meteo historical daily weather, using only the Python standard library."""

from datetime import date, timedelta
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
EARLIEST = date(1940, 1, 1)
DAILY = ("weather_code", "temperature_2m_max", "temperature_2m_min", "precipitation_sum", "snowfall_sum", "wind_speed_10m_max")


def latest_available(today=None):
    """ERA5 has a roughly five-day publication delay."""
    return (today or date.today()) - timedelta(days=5)


def parse_birthdate(value, *, today=None):
    """Parse a typed French date and enforce the available ERA5 interval."""
    value = value.strip()
    if not re.fullmatch(r"\d{2}/\d{2}/\d{4}", value):
        raise ValueError("Saisissez la date au format JJ/MM/AAAA (ex. 24/08/1985).")
    day, month, year = map(int, value.split("/"))
    try:
        birthday = date(year, month, day)
    except ValueError as exc:
        raise ValueError("Cette date n'existe pas. Vérifiez le jour et le mois.") from exc
    if not EARLIEST <= birthday <= latest_available(today):
        raise ValueError(f"Choisissez une date entre le 01/01/1940 et le {latest_available(today):%d/%m/%Y}.")
    return birthday


def describe(code):
    labels = {
        0: "Ciel dégagé", 1: "Peu nuageux", 2: "Partiellement nuageux", 3: "Couvert",
        45: "Brouillard", 48: "Brouillard givrant", 51: "Bruine légère",
        53: "Bruine modérée", 55: "Bruine forte", 56: "Bruine verglaçante",
        57: "Bruine verglaçante forte", 61: "Pluie faible", 63: "Pluie modérée",
        65: "Forte pluie", 66: "Pluie verglaçante", 67: "Forte pluie verglaçante",
        71: "Faible neige", 73: "Neige modérée", 75: "Forte neige",
        77: "Grains de neige", 80: "Averses faibles", 81: "Averses modérées",
        82: "Averses violentes", 85: "Averses de neige", 86: "Fortes averses de neige",
        95: "Orage", 96: "Orage avec grêle", 99: "Fort orage avec grêle",
    }
    return labels.get(code, "Conditions non disponibles")


def get_weather(latitude, longitude, birthday, *, opener=urlopen, today=None):
    if not isinstance(birthday, date) or not EARLIEST <= birthday <= latest_available(today):
        raise ValueError("La date doit être comprise entre 1940 et les données ERA5 disponibles (J−5).")
    if not 41 <= latitude <= 51.5 or not -5.5 <= longitude <= 9.8:
        raise ValueError("Choisissez un point en France métropolitaine (Corse comprise).")
    params = {
        "latitude": latitude, "longitude": longitude,
        "start_date": birthday.isoformat(), "end_date": birthday.isoformat(),
        "daily": ",".join(DAILY), "timezone": "Europe/Paris", "models": "era5",
    }
    try:
        with opener(ARCHIVE + "?" + urlencode(params), timeout=20) as response:
            payload = json.load(response)
    except (HTTPError, URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        raise RuntimeError("Le service météo est momentanément indisponible.") from exc
    if payload.get("error"):
        raise RuntimeError("Open-Meteo n'a pas pu fournir les données demandées.")
    daily = payload.get("daily") or {}
    if daily.get("time") != [birthday.isoformat()]:
        raise RuntimeError("Aucune donnée météo disponible pour cette date et ce lieu.")
    return {key: (daily.get(key) or [None])[0] for key in DAILY}
