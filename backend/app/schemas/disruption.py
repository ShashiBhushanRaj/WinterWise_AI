
from typing import Literal

from pydantic import BaseModel, Field


DisruptionType = Literal[
    "snowfall",
    "heavy_rain",
    "dense_fog",
    "extreme_cold",
    "strong_wind",
]

DisruptionSeverity = Literal[
    "low",
    "moderate",
    "high",
    "severe",
]


class DisruptionSimulationRequest(BaseModel):
    destination_id: int = Field(gt=0)
    disruption_type: DisruptionType
    severity: DisruptionSeverity


class AffectedActivity(BaseModel):
    activity_id: int
    activity_name: str
    impact_score: int = Field(ge=0, le=100)
    impact_level: DisruptionSeverity
    explanation: str


class DisruptionSimulationResponse(BaseModel):
    trip_id: int
    destination_id: int
    destination_name: str
    disruption_type: DisruptionType
    severity: DisruptionSeverity
    overall_impact_score: int = Field(ge=0, le=100)
    overall_impact_level: DisruptionSeverity
    affected_activities: list[AffectedActivity]
    affected_activities_count: int
    recommendations: list[str]
    simulation_only: bool = True
    disclaimer: str = (
        "This is a scenario simulation, not a verified weather alert, "
        "road closure report, or confirmation of travel safety."
    )
