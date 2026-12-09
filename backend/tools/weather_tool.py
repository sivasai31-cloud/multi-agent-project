import logging
from datetime import date, timedelta
from typing import Optional, Dict, Any
import httpx
from config import settings

logger = logging.getLogger(__name__)


def _weather_code_to_text(code: int) -> str:
    mapping = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Foggy",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        95: "Thunderstorm",
    }
    return mapping.get(code, "Variable conditions")


async def get_weather_forecast(
    latitude: Optional[float],
    longitude: Optional[float],
    departure_date: date,
    return_date: date,
) -> Dict[str, Any]:
    """
    Fetch real weather data from OpenWeatherMap (if key set) or Open-Meteo (free open-data API).
    For dates beyond the 16-day forecast window, uses Open-Meteo historical data for the same
    calendar period last year as a seasonal climate indicator.
    """
    if latitude is None or longitude is None:
        return {
            "summary": "Weather data unavailable (location coordinates could not be resolved).",
            "avg_temp_c": None,
            "min_temp_c": None,
            "max_temp_c": None,
            "precipitation_chance": None,
            "seasonal_suitability": "Unknown - verify closer to departure",
            "source_label": "unavailable",
        }

    if settings.OPENWEATHER_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    "https://api.openweathermap.org/data/2.5/forecast",
                    params={
                        "lat": latitude,
                        "lon": longitude,
                        "appid": settings.OPENWEATHER_API_KEY,
                        "units": "metric",
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    items = data.get("list", [])
                    if items:
                        temps = [x["main"]["temp"] for x in items]
                        descs = [x["weather"][0]["description"] for x in items if x.get("weather")]
                        avg_t = round(sum(temps) / len(temps), 1)
                        return {
                            "summary": f"Forecast: {descs[0].capitalize() if descs else 'Mild'}, avg {avg_t}°C",
                            "avg_temp_c": avg_t,
                            "min_temp_c": round(min(temps), 1),
                            "max_temp_c": round(max(temps), 1),
                            "precipitation_chance": None,
                            "seasonal_suitability": "Suitable" if 5 <= avg_t <= 34 else "Extreme temperatures expected",
                            "source_label": "live_api (OpenWeatherMap)",
                        }
        except Exception as exc:
            logger.warning("OpenWeatherMap failed: %s", exc)

    today = date.today()
    days_ahead = (departure_date - today).days

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            if 0 <= days_ahead <= 14:
                end_dt = min(return_date, today + timedelta(days=15))
                resp = await client.get(
                    "https://api.open-meteo.com/v1/forecast",
                    params={
                        "latitude": latitude,
                        "longitude": longitude,
                        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,weathercode",
                        "start_date": departure_date.isoformat(),
                        "end_date": end_dt.isoformat(),
                        "timezone": "auto",
                    },
                )
                source_label = "open_data_api (Open-Meteo Forecast)"
            else:
                # Use same calendar window from previous year as seasonal climate reference
                ref_start = departure_date.replace(year=today.year - 1)
                ref_end = return_date.replace(year=today.year - 1)
                if ref_end < ref_start:
                    ref_end = ref_start + timedelta(days=5)
                resp = await client.get(
                    "https://archive-api.open-meteo.com/v1/archive",
                    params={
                        "latitude": latitude,
                        "longitude": longitude,
                        "daily": "temperature_2m_max,temperature_2m_min,weathercode",
                        "start_date": ref_start.isoformat(),
                        "end_date": ref_end.isoformat(),
                        "timezone": "auto",
                    },
                )
                source_label = "open_data_api (Open-Meteo Historical Climate)"

            if resp.status_code == 200:
                data = resp.json().get("daily", {})
                max_temps = [t for t in data.get("temperature_2m_max", []) if t is not None]
                min_temps = [t for t in data.get("temperature_2m_min", []) if t is not None]
                precip = [p for p in data.get("precipitation_probability_max", []) if p is not None]
                codes = [c for c in data.get("weathercode", []) if c is not None]

                if max_temps and min_temps:
                    avg_t = round((sum(max_temps) / len(max_temps) + sum(min_temps) / len(min_temps)) / 2, 1)
                    cond = _weather_code_to_text(codes[0]) if codes else "Seasonal conditions"
                    suitability = (
                        "Ideal"
                        if 12 <= avg_t <= 28
                        else ("Suitable with layering" if 5 <= avg_t < 12 or 28 < avg_t <= 33 else "Challenging weather")
                    )
                    return {
                        "summary": f"{cond}, average {avg_t}°C ({round(min(min_temps),1)}°C to {round(max(max_temps),1)}°C)",
                        "avg_temp_c": avg_t,
                        "min_temp_c": round(min(min_temps), 1),
                        "max_temp_c": round(max(max_temps), 1),
                        "precipitation_chance": round(sum(precip) / len(precip)) if precip else None,
                        "seasonal_suitability": suitability,
                        "source_label": source_label,
                    }
    except Exception as exc:
        logger.warning("Open-Meteo failed: %s", exc)

    return {
        "summary": "Seasonal weather forecast unavailable; pack layers and check 7 days prior.",
        "avg_temp_c": None,
        "min_temp_c": None,
        "max_temp_c": None,
        "precipitation_chance": None,
        "seasonal_suitability": "Estimated - check forecast closer to travel",
        "source_label": "unavailable",
    }
