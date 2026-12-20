
from datetime import datetime, timezone

import pytest

from app.services.weather_service import WeatherProviderError
from app.schemas.weather import (
    CurrentWeather,
    HourlyWeather,
    WeatherForecastResponse,
)


def sample_weather():
    now = datetime.now(timezone.utc)

    return WeatherForecastResponse(
        latitude=32.24,
        longitude=77.19,
        timezone="Asia/Kolkata",
        fetched_at=now,
        forecast_days=3,
        current=CurrentWeather(
            time=now,
            temperature_c=-2.0,
            feels_like_c=-5.0,
            humidity_percent=80,
            precipitation_mm=0.5,
            snowfall_cm=1.2,
            weather_code=71,
            wind_speed_kmh=15,
            wind_gusts_kmh=25,
        ),
        hourly=[
            HourlyWeather(
                time=now,
                temperature_c=-2.0,
                feels_like_c=-5.0,
                humidity_percent=80,
                precipitation_probability_percent=70,
                precipitation_mm=0.5,
                snowfall_cm=1.2,
                snow_depth_m=0.1,
                visibility_m=5000,
                wind_speed_kmh=15,
                wind_gusts_kmh=25,
                weather_code=71,
            )
        ],
    )


def test_weather_forecast_success(client, monkeypatch):
    from app.api.v1 import weather

    async def mock_weather(**kwargs):
        return sample_weather()

    monkeypatch.setattr(
        weather,
        "get_weather_forecast",
        mock_weather,
    )

    response = client.get(
        "/api/v1/weather/forecast",
        params={
            "latitude": 32.24,
            "longitude": 77.19,
            "forecast_days": 3,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["provider"] == "Open-Meteo"
    assert data["current"]["temperature_c"] == -2.0
    assert data["current"]["snowfall_cm"] == 1.2
    assert len(data["hourly"]) == 1


def test_weather_invalid_latitude(client):
    response = client.get(
        "/api/v1/weather/forecast",
        params={
            "latitude": 100,
            "longitude": 77,
        },
    )

    assert response.status_code == 422


def test_weather_invalid_longitude(client):
    response = client.get(
        "/api/v1/weather/forecast",
        params={
            "latitude": 32,
            "longitude": 200,
        },
    )

    assert response.status_code == 422


def test_weather_invalid_forecast_days(client):
    response = client.get(
        "/api/v1/weather/forecast",
        params={
            "latitude": 32,
            "longitude": 77,
            "forecast_days": 10,
        },
    )

    assert response.status_code == 422


def test_weather_provider_failure(client, monkeypatch):
    from app.api.v1 import weather

    async def mock_weather(**kwargs):
        raise WeatherProviderError("Provider unavailable")

    monkeypatch.setattr(
        weather,
        "get_weather_forecast",
        mock_weather,
    )

    response = client.get(
        "/api/v1/weather/forecast",
        params={
            "latitude": 32.24,
            "longitude": 77.19,
        },
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Weather data is temporarily unavailable."
    )


def test_weather_usage_endpoint(client, monkeypatch):
    from app.api.v1 import weather

    mock_usage = {
        "date_utc": "2026-12-18",
        "daily_budget": 5000,
        "requests_used": 120,
        "requests_remaining": 4880,
        "usage_percentage": 2.4,
        "successful_requests": 115,
        "failed_requests": 5,
        "warning": "normal",
        "last_updated": None,
    }

    monkeypatch.setattr(
        weather,
        "get_weather_usage",
        lambda: mock_usage,
    )

    response = client.get("/api/v1/weather/usage")

    assert response.status_code == 200
    assert response.json()["requests_used"] == 120
    assert response.json()["requests_remaining"] == 4880


def test_weather_quota_exceeded(client, monkeypatch):
    from app.api.v1 import weather
    from app.services.weather_usage import WeatherQuotaExceeded

    async def mock_weather(**kwargs):
        raise WeatherQuotaExceeded("Daily budget exhausted")

    monkeypatch.setattr(
        weather,
        "get_weather_forecast",
        mock_weather,
    )

    response = client.get(
        "/api/v1/weather/forecast",
        params={
            "latitude": 32.24,
            "longitude": 77.19,
        },
    )

    assert response.status_code == 429
