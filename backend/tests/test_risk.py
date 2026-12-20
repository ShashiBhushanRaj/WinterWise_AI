
from types import SimpleNamespace

import pytest

from app.risk_engine import assess_weather_risk
from app.risk_engine.feature_engineering import (
    extract_weather_features,
)
from app.risk_engine.risk_calculator import calculate_risk


def test_feature_extraction():
    weather = SimpleNamespace(
        temperature_c=-3.0,
        feels_like_c=-7.0,
        humidity_percent=80,
        precipitation_probability_percent=70,
        precipitation_mm=5.0,
        snowfall_cm=3.0,
        snow_depth_m=0.2,
        visibility_m=500,
        wind_speed_kmh=20,
        wind_gusts_kmh=45,
        weather_code=71,
    )

    features = extract_weather_features(weather)

    assert features["temperature_c"] == -3.0
    assert features["snowfall_cm"] == 3.0
    assert features["visibility_m"] == 500.0


def test_high_weather_risk():
    features = {
        "temperature_c": -5.0,
        "snowfall_cm": 5.0,
        "precipitation_mm": 10.0,
        "visibility_m": 200.0,
        "wind_gusts_kmh": 80.0,
        "snow_depth_m": 0.3,
    }

    result = calculate_risk(features)

    assert result["score"] == 100.0
    assert result["category"] == "Critical"


def test_low_weather_risk():
    features = {
        "temperature_c": 15.0,
        "snowfall_cm": 0.0,
        "precipitation_mm": 0.0,
        "visibility_m": 5000.0,
        "wind_gusts_kmh": 10.0,
        "snow_depth_m": 0.0,
    }

    result = calculate_risk(features)

    assert result["score"] == 0.0
    assert result["category"] == "Low"


def test_missing_weather_data():
    result = calculate_risk({})

    assert result["score"] is None
    assert result["category"] == "Unknown"


def test_risk_assessment_explanation():
    weather = SimpleNamespace(
        temperature_c=-4.0,
        feels_like_c=-8.0,
        humidity_percent=85,
        precipitation_probability_percent=90,
        precipitation_mm=8.0,
        snowfall_cm=4.0,
        snow_depth_m=0.2,
        visibility_m=400,
        wind_speed_kmh=30,
        wind_gusts_kmh=55,
        weather_code=71,
    )

    result = assess_weather_risk(weather)

    assert result["score"] is not None
    assert result["category"] in [
        "Low",
        "Moderate",
        "High",
        "Critical",
    ]

    assert result["explanation"]["reasons"]
    assert result["explanation"]["recommendations"]
    assert result["explanation"]["limitations"]


def test_nan_weather_value_is_ignored():
    weather = SimpleNamespace(
        temperature_c=float("nan"),
    )

    features = extract_weather_features(weather)

    assert features["temperature_c"] is None
    assert calculate_risk(features)["score"] is None
