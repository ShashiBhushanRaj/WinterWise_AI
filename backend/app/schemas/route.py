
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class RouteRequest(BaseModel):
    start_latitude: float = Field(ge=-90, le=90)
    start_longitude: float = Field(ge=-180, le=180)
    end_latitude: float = Field(ge=-90, le=90)
    end_longitude: float = Field(ge=-180, le=180)


class RouteOption(BaseModel):
    distance_m: float
    duration_s: float
    geometry: dict[str, Any]


class RouteResponse(BaseModel):
    provider: str = "OSRM"
    attribution: str = "© OpenStreetMap contributors"
    fetched_at: datetime
    routes: list[RouteOption]
