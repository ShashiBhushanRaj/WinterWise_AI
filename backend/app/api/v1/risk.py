from fastapi import APIRouter, HTTPException, Query

from app.schemas.risk import WinterRiskResponse
from app.services.risk_service import assess_winter_risk
from app.services.weather_service import WeatherProviderError
from app.services.weather_usage import WeatherQuotaExceeded


router = APIRouter(prefix="/risk", tags=["Winter Risk Intelligence"])


@router.get("/assess", response_model=WinterRiskResponse)
async def assess_risk(
    latitude: float = Query(ge=-90, le=90),
    longitude: float = Query(ge=-180, le=180),
    forecast_days: int = Query(default=3, ge=1, le=7),
):
    try:
        return await assess_winter_risk(
            latitude=latitude,
            longitude=longitude,
            forecast_days=forecast_days,
        )

    except WeatherQuotaExceeded:
        raise HTTPException(
            status_code=429,
            detail="Daily weather request budget exhausted.",
        )

    except WeatherProviderError:
        raise HTTPException(
            status_code=502,
            detail="Winter risk assessment is temporarily unavailable.",
        )