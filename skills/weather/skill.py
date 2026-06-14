"""
Weather Skill
=============
Free, no-API-key weather data via Open-Meteo (https://open-meteo.com).
Uses Open-Meteo's free geocoding API to resolve city names to coordinates.
"""

import re
import requests

MANIFEST = {
    "name": "weather",
    "description": "Get current weather and forecast for any city (free, no API key).",
    "triggers": ["weather", "temperature", "forecast", "how hot", "how cold", "rain"],
}

WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Freezing fog", 51: "Light drizzle", 53: "Drizzle",
    55: "Dense drizzle", 61: "Slight rain", 63: "Rain", 65: "Heavy rain",
    71: "Slight snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains",
    80: "Rain showers", 81: "Rain showers", 82: "Violent rain showers",
    85: "Snow showers", 86: "Heavy snow showers", 95: "Thunderstorm",
    96: "Thunderstorm with hail", 99: "Thunderstorm with heavy hail",
}


def match(text: str) -> bool:
    return any(trigger in text for trigger in MANIFEST["triggers"])


def _extract_city(text: str) -> str:
    # Look for "in <city>" or "for <city>" or "at <city>"
    m = re.search(r"(?:in|for|at)\s+([a-zA-Z\s]+)", text)
    if m:
        return m.group(1).strip().rstrip("?.!")
    return ""


def handle(text: str, kernel) -> str:
    city = _extract_city(text)
    if not city:
        city = kernel.memory.get_fact("default_city", "")
    if not city:
        return ("Which city? e.g. 'weather in Lahore'. "
                "You can also say 'set default city to <city>'.")

    try:
        # 1. Geocode city -> lat/lon (free, no key)
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1},
            timeout=10,
        ).json()
        if not geo.get("results"):
            return f"Couldn't find location '{city}'."
        loc = geo["results"][0]
        lat, lon = loc["latitude"], loc["longitude"]
        place_name = f"{loc['name']}, {loc.get('country', '')}"

        # 2. Get weather (free, no key)
        weather = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat, "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
                "daily": "temperature_2m_max,temperature_2m_min",
                "timezone": "auto",
            },
            timeout=10,
        ).json()

        current = weather["current"]
        code = current["weather_code"]
        desc = WEATHER_CODES.get(code, "Unknown")
        temp = current["temperature_2m"]
        humidity = current["relative_humidity_2m"]
        wind = current["wind_speed_10m"]
        tmax = weather["daily"]["temperature_2m_max"][0]
        tmin = weather["daily"]["temperature_2m_min"][0]

        return (
            f"Weather in {place_name}:\n"
            f"  {desc}, {temp}°C (feels like range {tmin}°C - {tmax}°C)\n"
            f"  Humidity: {humidity}% | Wind: {wind} km/h"
        )
    except Exception as e:
        return f"Couldn't fetch weather right now: {e}"
