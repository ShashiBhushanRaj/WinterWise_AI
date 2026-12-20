
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CurrentWeather(BaseModel):
    time: datetime
    temperature_c: Optional[float] = None
    feels_like_c: Optional[float] = None
    humidity_percent: Optional[float] = None
    precipitation_mm: Optional[float] = None
    snowfall_cm: Optional[float] = None
    weather_code: Optional[int] = None
    wind_speed_kmh: Optional[float] = None
    wind_gusts_kmh: Optional[float] = None


class HourlyWeather(BaseModel):
    time: datetime
    temperature_c: Optional[float] = None
    feels_like_c: Optional[float] = None
    humidity_percent: Optional[float] = None
    precipitation_probability_percent: Optional[float] = None
    precipitation_mm: Optional[float] = None
    snowfall_cm: Optional[float] = None
    snow_depth_m: Optional[float] = None
    visibility_m: Optional[float] = None
    wind_speed_kmh: Optional[float] = None
    wind_gusts_kmh: Optional[float] = None
    weather_code: Optional[int] = None


class WeatherForecastResponse(BaseModel):
    provider: str = "Open-Meteo"
    attribution: str = "Weather data by Open-Meteo.com"
    latitude: float
    longitude: float
    timezone: str
    fetched_at: datetime
    forecast_days: int = Field(ge=1, le=7)
    current: CurrentWeather
    hourly: list[HourlyWeather]
