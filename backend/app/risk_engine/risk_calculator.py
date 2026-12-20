
from typing import Any


WEIGHTS = {
    "snowfall": 25,
    "visibility": 25,
    "precipitation": 15,
    "wind_gusts": 15,
    "snow_depth": 10,
    "freezing": 10,
}


def _clamp(value: float) -> float:
    return max(0.0, min(100.0, value))


def _risk_from_thresholds(
    value: float,
    low: float,
    high: float,
) -> float:
    if value <= low:
        return 0.0

    if value >= high:
        return 100.0

    return ((value - low) / (high - low)) * 100.0


def calculate_risk(features: dict[str, Any]) -> dict:
    """
    Calculate a heuristic winter-weather risk score.

    This is a weather-based screening score, not a verified
    road-condition or official travel-safety assessment.
    """

    components = {}

    snowfall = features.get("snowfall_cm")
    if snowfall is not None:
        components["snowfall"] = _risk_from_thresholds(
            snowfall, 0.0, 5.0
        )

    visibility = features.get("visibility_m")
    if visibility is not None:
        components["visibility"] = (
            100.0 - _risk_from_thresholds(
                visibility, 200.0, 2000.0
            )
        )

    precipitation = features.get("precipitation_mm")
    if precipitation is not None:
        components["precipitation"] = _risk_from_thresholds(
            precipitation, 0.0, 10.0
        )

    wind_gusts = features.get("wind_gusts_kmh")
    if wind_gusts is not None:
        components["wind_gusts"] = _risk_from_thresholds(
            wind_gusts, 20.0, 80.0
        )

    snow_depth = features.get("snow_depth_m")
    if snow_depth is not None:
        components["snow_depth"] = _risk_from_thresholds(
            snow_depth, 0.0, 0.30
        )

    temperature = features.get("temperature_c")
    if temperature is not None:
        components["freezing"] = (
            100.0 if temperature <= 0.0 else
            _risk_from_thresholds(temperature, 0.0, 5.0)
            if temperature < 5.0 else 0.0
        )

    if not components:
        return {
            "score": None,
            "category": "Unknown",
            "components": {},
            "data_completeness_percent": 0.0,
        }

    available_weight = sum(
        WEIGHTS[name] for name in components
    )

    score = sum(
        components[name] * WEIGHTS[name]
        for name in components
    ) / available_weight

    score = round(_clamp(score), 1)

    if score < 20:
        category = "Low"
    elif score < 40:
        category = "Moderate"
    elif score < 70:
        category = "High"
    else:
        category = "Critical"

    completeness = round(
        available_weight / sum(WEIGHTS.values()) * 100,
        1,
    )

    return {
        "score": score,
        "category": category,
        "components": {
            name: round(value, 1)
            for name, value in components.items()
        },
        "data_completeness_percent": completeness,
    }
