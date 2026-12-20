
from typing import Any


def _number(value: Any) -> float | None:
    """Convert a weather value to a finite float."""
    if value is None or isinstance(value, bool):
        return None

    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        return None

    if result != result or result in (float("inf"), float("-inf")):
        return None

    return result


def extract_weather_features(weather: Any) -> dict:
    """
    Extract normalized weather features from a CurrentWeather
    or HourlyWeather Pydantic model.
    """

    return {
        "temperature_c": _number(
            getattr(weather, "temperature_c", None)
        ),
        "feels_like_c": _number(
            getattr(weather, "feels_like_c", None)
        ),
        "humidity_percent": _number(
            getattr(weather, "humidity_percent", None)
        ),
        "precipitation_probability_percent": _number(
            getattr(
                weather,
                "precipitation_probability_percent",
                None,
            )
        ),
        "precipitation_mm": _number(
            getattr(weather, "precipitation_mm", None)
        ),
        "snowfall_cm": _number(
            getattr(weather, "snowfall_cm", None)
        ),
        "snow_depth_m": _number(
            getattr(weather, "snow_depth_m", None)
        ),
        "visibility_m": _number(
            getattr(weather, "visibility_m", None)
        ),
        "wind_speed_kmh": _number(
            getattr(weather, "wind_speed_kmh", None)
        ),
        "wind_gusts_kmh": _number(
            getattr(weather, "wind_gusts_kmh", None)
        ),
        "weather_code": getattr(weather, "weather_code", None),
    }
