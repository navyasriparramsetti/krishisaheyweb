"""Live agricultural weather and rainfall forecast via Open-Meteo (no API key required)."""

from __future__ import annotations

from typing import Any

import requests

INDIAN_AGRI_HUBS: dict[str, dict[str, Any]] = {
    "Karnal, Haryana": {"lat": 29.6857, "lon": 76.9905, "zone": "Trans-Gangetic Plains"},
    "Ludhiana, Punjab": {"lat": 30.9010, "lon": 75.8573, "zone": "Trans-Gangetic Plains"},
    "Indore, Madhya Pradesh": {"lat": 22.7196, "lon": 75.8577, "zone": "Central Plateau & Hills"},
    "Nashik, Maharashtra": {"lat": 19.9975, "lon": 73.7898, "zone": "Western Plateau & Hills"},
    "Guntur, Andhra Pradesh": {"lat": 16.3067, "lon": 80.4365, "zone": "East Coast Plains"},
    "Varanasi, Uttar Pradesh": {"lat": 25.3176, "lon": 82.9739, "zone": "Middle Gangetic Plains"},
    "Anand, Gujarat": {"lat": 22.5645, "lon": 72.9289, "zone": "Gujarat Plains & Hills"},
    "Coimbatore, Tamil Nadu": {"lat": 11.0168, "lon": 76.9558, "zone": "Southern Plateau & Hills"},
    "Patna, Bihar": {"lat": 25.5941, "lon": 85.1376, "zone": "Middle Gangetic Plains"},
    "Jaipur, Rajasthan": {"lat": 26.9124, "lon": 75.7873, "zone": "Western Dry Region"},
}

WMO_WEATHER_LABELS: dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Light rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Light snow",
    80: "Light rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Severe thunderstorm with hail",
}


def fetch_weather_forecast(lat: float, lon: float) -> dict[str, Any]:
    """Fetch current conditions and 7-day agricultural forecast from Open-Meteo."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code",
        "daily": (
            "weather_code,temperature_2m_max,temperature_2m_min,"
            "precipitation_sum,precipitation_probability_max,et0_fao_evapotranspiration,wind_speed_10m_max"
        ),
        "timezone": "Asia/Kolkata",
        "forecast_days": 7,
    }
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    current = data.get("current", {})
    daily = data.get("daily", {})

    daily_rows = []
    dates = daily.get("time", [])
    for idx, date_str in enumerate(dates):
        code = int(daily.get("weather_code", [0])[idx] or 0)
        daily_rows.append(
            {
                "date": date_str,
                "condition": WMO_WEATHER_LABELS.get(code, f"Code {code}"),
                "temp_max": daily.get("temperature_2m_max", [0])[idx],
                "temp_min": daily.get("temperature_2m_min", [0])[idx],
                "rain_mm": daily.get("precipitation_sum", [0])[idx],
                "rain_prob": daily.get("precipitation_probability_max", [0])[idx],
                "et0_mm": daily.get("et0_fao_evapotranspiration", [0])[idx],
                "wind_kmh": daily.get("wind_speed_10m_max", [0])[idx],
            }
        )

    cur_code = int(current.get("weather_code", 0) or 0)
    return {
        "current": {
            "temp_c": current.get("temperature_2m"),
            "humidity_pct": current.get("relative_humidity_2m"),
            "precip_mm": current.get("precipitation"),
            "wind_kmh": current.get("wind_speed_10m"),
            "condition": WMO_WEATHER_LABELS.get(cur_code, f"Code {cur_code}"),
        },
        "daily": daily_rows,
        "total_7d_rain_mm": round(sum(float(r["rain_mm"] or 0) for r in daily_rows), 1),
        "avg_7d_et0_mm": round(
            sum(float(r["et0_mm"] or 0) for r in daily_rows) / max(len(daily_rows), 1), 2
        ),
    }
