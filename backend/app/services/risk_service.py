from datetime import datetime, timezone

from app.schemas.risk import (
    HourlyRisk,
    RiskFactor,
    WinterRiskResponse,
)
from app.schemas.weather import HourlyWeather
from app.services.weather_service import get_weather_forecast


def classify_risk(score: int) -> str:
    if score >= 75:
        return "severe"
    if score >= 50:
        return "high"
    if score >= 25:
        return "moderate"
    return "low"


def calculate_hourly_risk(weather: HourlyWeather) -> HourlyRisk:
    factors: list[RiskFactor] = []
    score = 0

    # 1. Snowfall risk
    snowfall = weather.snowfall_cm or 0

    if snowfall >= 2:
        points = 30
        explanation = "Heavy hourly snowfall detected."
    elif snowfall >= 0.5:
        points = 20
        explanation = "Moderate hourly snowfall detected."
    elif snowfall > 0:
        points = 10
        explanation = "Light snowfall detected."
    else:
        points = 0
        explanation = ""

    if points:
        score += points
        factors.append(
            RiskFactor(
                name="snowfall",
                score=points,
                explanation=explanation,
            )
        )

    # 2. Visibility risk
    visibility = weather.visibility_m

    if visibility is not None:
        if visibility < 500:
            points = 30
            explanation = "Very low visibility."
        elif visibility < 1000:
            points = 22
            explanation = "Low visibility."
        elif visibility < 3000:
            points = 12
            explanation = "Reduced visibility."
        else:
            points = 0
            explanation = ""

        if points:
            score += points
            factors.append(
                RiskFactor(
                    name="visibility",
                    score=points,
                    explanation=explanation,
                )
            )

    # 3. Wind risk
    gusts = weather.wind_gusts_kmh or 0
    wind = weather.wind_speed_kmh or 0

    if gusts >= 70 or wind >= 50:
        points = 25
        explanation = "Very strong wind conditions."
    elif gusts >= 50 or wind >= 35:
        points = 15
        explanation = "Strong wind conditions."
    else:
        points = 0
        explanation = ""

    if points:
        score += points
        factors.append(
            RiskFactor(
                name="wind",
                score=points,
                explanation=explanation,
            )
        )

    # 4. Precipitation risk
    precipitation = weather.precipitation_mm or 0
    probability = (
        weather.precipitation_probability_percent or 0
    )

    if precipitation >= 5 or probability >= 80:
        points = 20
        explanation = "High precipitation potential."
    elif precipitation >= 1 or probability >= 60:
        points = 12
        explanation = "Moderate precipitation potential."
    else:
        points = 0
        explanation = ""

    if points:
        score += points
        factors.append(
            RiskFactor(
                name="precipitation",
                score=points,
                explanation=explanation,
            )
        )

    # 5. Extreme cold
    temperature = weather.temperature_c

    if temperature is not None:
        if temperature <= -10:
            points = 20
            explanation = "Extremely low air temperature."
        elif temperature <= -5:
            points = 12
            explanation = "Very cold air temperature."
        else:
            points = 0
            explanation = ""

        if points:
            score += points
            factors.append(
                RiskFactor(
                    name="extreme_cold",
                    score=points,
                    explanation=explanation,
                )
            )

    # 6. Severe weather codes (WMO)
    code = weather.weather_code

    if code in (95, 96, 99):
        points = 30
        score += points

        factors.append(
            RiskFactor(
                name="thunderstorm",
                score=points,
                explanation="Thunderstorm conditions indicated.",
            )
        )

    score = min(score, 100)

    return HourlyRisk(
        time=weather.time,
        score=score,
        level=classify_risk(score),
        factors=factors,
    )


async def assess_winter_risk(
    latitude: float,
    longitude: float,
    forecast_days: int = 3,
) -> WinterRiskResponse:

    forecast = await get_weather_forecast(
        latitude=latitude,
        longitude=longitude,
        forecast_days=forecast_days,
    )

    hourly_risks = [
        calculate_hourly_risk(hour)
        for hour in forecast.hourly
    ]

    overall_score = max(
        (item.score for item in hourly_risks),
        default=0,
    )

    overall_level = classify_risk(overall_score)

    summaries = {
        "low": "Weather indicators suggest relatively low winter risk.",
        "moderate": "Some winter weather hazards may affect travel.",
        "high": "Significant winter weather hazards are forecast.",
        "severe": "Severe weather indicators detected. Reassess travel plans.",
    }

    return WinterRiskResponse(
        latitude=forecast.latitude,
        longitude=forecast.longitude,
        fetched_at=datetime.now(timezone.utc),
        overall_score=overall_score,
        overall_level=overall_level,
        summary=summaries[overall_level],
        hourly_risks=hourly_risks,
    )