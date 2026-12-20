
from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.weather import WeatherForecastResponse
from app.services.weather_service import (
    WeatherProviderError,
    get_weather_forecast,
)
from app.services.weather_usage import (
    WeatherQuotaExceeded,
    get_weather_usage,
)

router = APIRouter(prefix="/weather", tags=["Weather"])

@router.get("/usage")
def weather_usage():
    return get_weather_usage()

@router.get(
    "/forecast",
    response_model=WeatherForecastResponse,
)

async def weather_forecast(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    forecast_days: int = Query(3, ge=1, le=7),
):
    try:
        return await get_weather_forecast(
            latitude=latitude,
            longitude=longitude,
            forecast_days=forecast_days,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    except WeatherProviderError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Weather data is temporarily unavailable.",
        ) from exc
        
    except WeatherQuotaExceeded as exc:
       raise HTTPException(
        status_code=429,
        detail="Daily weather request budget exhausted. Try again tomorrow.",
    ) from exc
