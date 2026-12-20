
from datetime import datetime, timezone
from typing import Any

import httpx

from app.schemas.weather import (
    CurrentWeather,
    HourlyWeather,
    WeatherForecastResponse,
)

from app.services.weather_usage import (
    reserve_weather_request,
    record_weather_result,
)


OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

HOURLY_FIELDS = [
    "temperature_2m",
    "apparent_temperature",
    "relative_humidity_2m",
    "precipitation_probability",
    "precipitation",
    "snowfall",
    "snow_depth",
    "visibility",
    "wind_speed_10m",
    "wind_gusts_10m",
    "weather_code",
]

CURRENT_FIELDS = [
    "temperature_2m",
    "relative_humidity_2m",
    "apparent_temperature",
    "precipitation",
    "snowfall",
    "weather_code",
    "wind_speed_10m",
    "wind_gusts_10m",
]


class WeatherProviderError(Exception):
    pass


def _get_value(data: dict[str, Any], key: str):
    return data.get(key)


async def get_weather_forecast(
    latitude: float,
    longitude: float,
    forecast_days: int = 3,
) -> WeatherForecastResponse:

    if not -90 <= latitude <= 90:
        raise ValueError("Latitude must be between -90 and 90.")

    if not -180 <= longitude <= 180:
        raise ValueError("Longitude must be between -180 and 180.")

    if not 1 <= forecast_days <= 7:
        raise ValueError("Forecast days must be between 1 and 7.")

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": ",".join(CURRENT_FIELDS),
        "hourly": ",".join(HOURLY_FIELDS),
        "forecast_days": forecast_days,
        "timezone": "auto",
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
        "precipitation_unit": "mm",
    }

    reserve_weather_request()

    try:
        timeout = httpx.Timeout(10.0, connect=5.0)

        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(
                OPEN_METEO_URL,
                params=params,
            )

            response.raise_for_status()
            payload = response.json()

       

    except httpx.TimeoutException as exc:
        record_weather_result(False)
        raise WeatherProviderError(
            "Weather provider request timed out."
        ) from exc

    except httpx.HTTPStatusError as exc:
        record_weather_result(False)
        raise WeatherProviderError(
            "Weather provider returned an unsuccessful response."
        ) from exc

    except httpx.RequestError as exc:
        record_weather_result(False)
        raise WeatherProviderError(
            "Could not connect to weather provider."
        ) from exc

    except ValueError as exc:
        record_weather_result(False)
        raise WeatherProviderError(
            "Weather provider returned invalid JSON."
        ) from exc

    try:
        current_data = payload["current"]
        hourly_data = payload["hourly"]

        current = CurrentWeather(
            time=current_data["time"],
            temperature_c=_get_value(
                current_data, "temperature_2m"
            ),
            feels_like_c=_get_value(
                current_data, "apparent_temperature"
            ),
            humidity_percent=_get_value(
                current_data, "relative_humidity_2m"
            ),
            precipitation_mm=_get_value(
                current_data, "precipitation"
            ),
            snowfall_cm=_get_value(
                current_data, "snowfall"
            ),
            weather_code=_get_value(
                current_data, "weather_code"
            ),
            wind_speed_kmh=_get_value(
                current_data, "wind_speed_10m"
            ),
            wind_gusts_kmh=_get_value(
                current_data, "wind_gusts_10m"
            ),
        )

        times = hourly_data["time"]

        if not isinstance(times, list) or not times:
            raise ValueError("Hourly forecast is empty.")

        hourly = []

        for index, forecast_time in enumerate(times[:24]):

            def value(field: str):
                values = hourly_data.get(field, [])
                return (
                    values[index]
                    if index < len(values)
                    else None
                )

            hourly.append(
                HourlyWeather(
                    time=forecast_time,
                    temperature_c=value("temperature_2m"),
                    feels_like_c=value("apparent_temperature"),
                    humidity_percent=value("relative_humidity_2m"),
                    precipitation_probability_percent=value(
                        "precipitation_probability"
                    ),
                    precipitation_mm=value("precipitation"),
                    snowfall_cm=value("snowfall"),
                    snow_depth_m=value("snow_depth"),
                    visibility_m=value("visibility"),
                    wind_speed_kmh=value("wind_speed_10m"),
                    wind_gusts_kmh=value("wind_gusts_10m"),
                    weather_code=value("weather_code"),
                )
            )
        record_weather_result(True)
        return WeatherForecastResponse(
            latitude=payload["latitude"],
            longitude=payload["longitude"],
            timezone=payload["timezone"],
            fetched_at=datetime.now(timezone.utc),
            forecast_days=forecast_days,
            current=current,
            hourly=hourly,
        )
        record_weather_result(True)

    except (KeyError, TypeError, ValueError) as exc:
        record_weather_result(False)
        raise WeatherProviderError(
            "Weather provider returned an unexpected response."
        ) from exc