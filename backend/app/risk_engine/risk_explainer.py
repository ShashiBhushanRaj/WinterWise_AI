
def explain_risk(features: dict, assessment: dict) -> dict:
    score = assessment.get("score")
    category = assessment.get("category")

    if score is None:
        return {
            "summary": "Insufficient weather data to assess risk.",
            "reasons": [],
            "recommendations": [
                "Obtain updated weather information before travel."
            ],
            "limitations": [
                "No reliable risk score could be calculated."
            ],
        }

    reasons = []
    recommendations = []

    snowfall = features.get("snowfall_cm")
    if snowfall is not None and snowfall >= 2:
        reasons.append(
            f"Snowfall is elevated at {snowfall:.1f} cm."
        )
        recommendations.append(
            "Check local snowfall and road-clearance advisories."
        )

    visibility = features.get("visibility_m")
    if visibility is not None and visibility < 1000:
        reasons.append(
            f"Visibility is reduced to {visibility:.0f} metres."
        )
        recommendations.append(
            "Avoid unnecessary travel in poor visibility."
        )

    precipitation = features.get("precipitation_mm")
    if precipitation is not None and precipitation >= 2:
        reasons.append(
            f"Precipitation is elevated at {precipitation:.1f} mm."
        )
        recommendations.append(
            "Check for slippery-road and weather advisories."
        )

    wind = features.get("wind_gusts_kmh")
    if wind is not None and wind >= 40:
        reasons.append(
            f"Wind gusts are strong at {wind:.1f} km/h."
        )
        recommendations.append(
            "Check for wind warnings and exposed-road restrictions."
        )

    snow_depth = features.get("snow_depth_m")
    if snow_depth is not None and snow_depth >= 0.1:
        reasons.append(
            f"Snow depth is {snow_depth:.2f} metres."
        )
        recommendations.append(
            "Check local road-clearing and accessibility updates."
        )

    temperature = features.get("temperature_c")
    if temperature is not None and temperature <= 0:
        reasons.append(
            f"Air temperature is below freezing ({temperature:.1f}°C)."
        )
        recommendations.append(
            "Check for possible ice and black-ice advisories."
        )

    if not reasons:
        reasons.append(
            "No major threshold-based weather risk factors "
            "were identified in the available measurements."
        )

    if not recommendations:
        recommendations.append(
            "Continue monitoring weather and local travel advisories."
        )

    return {
        "summary": (
            f"Weather-based risk is {category.lower()} "
            f"with a score of {score}/100."
        ),
        "reasons": reasons,
        "recommendations": list(dict.fromkeys(recommendations)),
        "limitations": [
            "This is a heuristic weather-risk assessment.",
            "It does not verify actual road, avalanche, "
            "landslide or traffic conditions.",
            "Follow official local authority advisories."
        ],
    }
