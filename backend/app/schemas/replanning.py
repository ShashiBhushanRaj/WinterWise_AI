
from typing import Literal

from pydantic import BaseModel, Field


class ReplannedActivity(BaseModel):
    activity_id: int | None = None
    activity_name: str
    original_activity_name: str | None = None
    action: Literal[
        "keep",
        "review",
        "postpone",
        "replace",
    ]
    reason: str
    is_suggested_alternative: bool = False


class ReplanningRequest(BaseModel):
    destination_id: int = Field(gt=0)
    disruption_type: Literal[
        "snowfall",
        "heavy_rain",
        "dense_fog",
        "extreme_cold",
        "strong_wind",
    ]
    severity: Literal[
        "low",
        "moderate",
        "high",
        "severe",
    ]


class ReplanningResponse(BaseModel):
    trip_id: int
    destination_id: int
    destination_name: str
    disruption_type: str
    severity: str
    original_activities_count: int
    proposed_activities: list[ReplannedActivity]
    changes_count: int
    summary: str
    requires_traveller_approval: bool = True
    saved_to_trip: bool = False
    simulation_only: bool = True
