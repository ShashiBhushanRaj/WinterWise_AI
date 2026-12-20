
from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.route import RouteResponse
from app.services.route_service import (
    RouteProviderError,
    get_route,
)

router = APIRouter(prefix="/routes", tags=["Routes"])


@router.get("/calculate", response_model=RouteResponse)
async def calculate_route(
    start_latitude: float = Query(..., ge=-90, le=90),
    start_longitude: float = Query(..., ge=-180, le=180),
    end_latitude: float = Query(..., ge=-90, le=90),
    end_longitude: float = Query(..., ge=-180, le=180),
):
    if (
        start_latitude == end_latitude
        and start_longitude == end_longitude
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Start and destination cannot be identical.",
        )

    try:
        return await get_route(
            start_latitude=start_latitude,
            start_longitude=start_longitude,
            end_latitude=end_latitude,
            end_longitude=end_longitude,
        )

    except RouteProviderError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Route calculation is temporarily unavailable.",
        ) from exc
