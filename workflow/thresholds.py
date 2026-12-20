from risk_engine import thresholds as T

FACTORS = ["visibility_m", "snowfall_cm", "temperature_c", "wind_speed_kmh"]


def _level_low_is_bad(value, limits):
    if value < limits["high"]:
        return "high"
    if value < limits["moderate"]:
        return "moderate"
    return None


def _level_high_is_bad(value, limits):
    if value > limits["high"]:
        return "high"
    if value > limits["moderate"]:
        return "moderate"
    return None


def calculate_segment_risk(segment_id, weather, road_status="unknown",
                           official_alert=None, source_timestamp=None):
    """weather: dict jisme visibility_m, snowfall_cm, temperature_c,
    wind_speed_kmh ho sakte hain. Missing value = None."""

    # 1) Verified closure sabse upar
    if road_status == "closed":
        return {"segment_id": segment_id, "score": None, "category": "closed",
                "factors": ["Verified road closure"], "data_confidence": "high",
                "source_timestamp": source_timestamp}

    score = 0
    factors = []
    known = 0

    checks = [
        ("visibility_m", _level_low_is_bad, T.VISIBILITY_M, "Low visibility"),
        ("snowfall_cm", _level_high_is_bad, T.SNOWFALL_CM_HR, "Snowfall"),
        ("temperature_c", _level_low_is_bad, T.TEMPERATURE_C, "Low temperature"),
        ("wind_speed_kmh", _level_high_is_bad, T.WIND_KMH, "Strong wind"),
    ]

    for key, fn, limits, label in checks:
        value = weather.get(key)
        if value is None:
            continue                     # missing: score nahi badhta, par known bhi nahi
        known += 1
        level = fn(value, limits)
        if level:
            score += T.POINTS[level]
            factors.append(f"{label} ({level}): {value}")

    if official_alert in T.ALERT_POINTS:
        score += T.ALERT_POINTS[official_alert]
        factors.append(f"Official {official_alert} alert")

    score = min(score, 100)

    # 2) Data kam hai to "safe" mat bolo
    if known < T.MIN_FACTORS_KNOWN:
        return {"segment_id": segment_id, "score": None, "category": "unknown",
                "factors": factors + ["Insufficient weather data"],
                "data_confidence": "low", "source_timestamp": source_timestamp}

    if score >= T.CATEGORY_HIGH_AT:
        category = "high"
    elif score >= T.CATEGORY_MODERATE_AT:
        category = "moderate"
    else:
        category = "low"

    # Open-Meteo model estimate hai, isliye confidence "high" nahi
    confidence = "medium" if known == len(FACTORS) else "low"

    return {"segment_id": segment_id, "score": score, "category": category,
            "factors": factors or ["No risk factors detected"],
            "data_confidence": confidence, "source_timestamp": source_timestamp}