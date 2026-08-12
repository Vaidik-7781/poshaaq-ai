"""
Weather service — OpenWeatherMap free tier.
1,000 API calls/day free.
Used by AI Stylist to give weather-appropriate outfit suggestions.
"""
import logging
from typing import Optional

import httpx

from config import settings

logger = logging.getLogger(__name__)

OWM_BASE = "https://api.openweathermap.org/data/2.5"

# fabric recommendations by temperature
TEMP_FABRIC_MAP = [
    (10,  "very cold",  ["wool", "fleece", "heavy cotton"], ["linen", "chiffon", "silk"]),
    (18,  "cold",       ["denim", "cotton", "wool blend"],  ["chiffon", "linen"]),
    (25,  "mild",       ["cotton", "linen", "denim"],       ["wool", "fleece"]),
    (32,  "warm",       ["cotton", "linen", "rayon"],       ["polyester", "wool"]),
    (999, "hot",        ["linen", "cotton", "chiffon"],     ["denim", "wool", "polyester"]),
]


async def get_current_weather(city: str) -> Optional[dict]:
    """
    Fetch current weather for a city.
    Returns structured weather dict or None if API fails.
    """
    if not settings.openweather_api_key:
        logger.warning("OPENWEATHER_API_KEY not set — skipping weather")
        return None

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                f"{OWM_BASE}/weather",
                params={
                    "q":     city,
                    "appid": settings.openweather_api_key,
                    "units": "metric",
                },
            )
            resp.raise_for_status()
            data = resp.json()

        temp    = data["main"]["temp"]
        feels   = data["main"]["feels_like"]
        cond    = data["weather"][0]["description"]
        humidity = data["main"]["humidity"]

        fabric_rec, fabric_avoid = _fabric_recommendation(temp)

        return {
            "city":           city,
            "temp_c":         round(temp, 1),
            "feels_like_c":   round(feels, 1),
            "condition":      cond,
            "humidity_pct":   humidity,
            "temp_label":     _temp_label(temp),
            "fabric_recommend": fabric_rec,
            "fabric_avoid":   fabric_avoid,
            "outfit_tip":     _outfit_tip(temp, cond),
        }

    except Exception as exc:
        logger.warning(f"Weather fetch failed for '{city}': {exc}")
        return None


async def get_weather_by_coords(lat: float, lon: float) -> Optional[dict]:
    """Fetch weather by GPS coordinates."""
    if not settings.openweather_api_key:
        return None

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                f"{OWM_BASE}/weather",
                params={
                    "lat":   lat,
                    "lon":   lon,
                    "appid": settings.openweather_api_key,
                    "units": "metric",
                },
            )
            resp.raise_for_status()
            data = resp.json()

        city = data.get("name", "your location")
        return await get_current_weather(city)

    except Exception as exc:
        logger.warning(f"Weather fetch failed for coords ({lat},{lon}): {exc}")
        return None


def _temp_label(temp: float) -> str:
    for threshold, label, _, _ in TEMP_FABRIC_MAP:
        if temp <= threshold:
            return label
    return "hot"


def _fabric_recommendation(temp: float) -> tuple[list, list]:
    for threshold, _, recommend, avoid in TEMP_FABRIC_MAP:
        if temp <= threshold:
            return recommend, avoid
    return ["linen", "cotton"], ["wool"]


def _outfit_tip(temp: float, condition: str) -> str:
    cond_lower = condition.lower()

    if "rain" in cond_lower or "drizzle" in cond_lower:
        return "Carry a light jacket or waterproof layer. Avoid white or delicate fabrics."
    if "snow" in cond_lower:
        return "Layer up with wool or thermal inner. Heavy outerwear essential."
    if "fog" in cond_lower or "mist" in cond_lower:
        return "Damp conditions — choose quick-dry fabrics. Dark colors look great today."
    if "clear" in cond_lower and temp > 28:
        return "Hot and sunny — light breathable fabrics and UV-protective clothing recommended."
    if "cloud" in cond_lower:
        return "Comfortable layering weather — ideal for denim jackets or light sweaters."

    if temp < 15:
        return "Chilly day — layer up with a sweater or jacket over your base outfit."
    if temp > 32:
        return "Very hot — stick to light, breathable fabrics. Avoid dark colors that absorb heat."

    return "Great weather for any outfit. Dress for your occasion!"
