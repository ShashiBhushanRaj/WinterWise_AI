
from typing import Literal

from pydantic import BaseModel, Field


EmergencyHazard = Literal[
    "snowfall",
    "heavy_rain",
    "dense_fog",
    "extreme_cold",
    "strong_wind",
    "general",
]

EmergencySeverity = Literal[
    "low",
    "moderate",
    "high",
    "severe",
]


class SafetyGuideRequest(BaseModel):
    destination_id: int = Field(gt=0)
    hazard_type: EmergencyHazard = "general"
    severity: EmergencySeverity = "moderate"


class SafetyChecklistItem(BaseModel):
    title: str
    description: str
    priority: Literal["low", "medium", "high", "critical"]


class EmergencyAction(BaseModel):
    situation: str
    action: str


class SafetyGuideResponse(BaseModel):
    trip_id: int
    destination_id: int
    destination_name: str
    hazard_type: EmergencyHazard
    severity: EmergencySeverity
    immediate_actions: list[EmergencyAction]
    preparation_checklist: list[SafetyChecklistItem]
    emergency_readiness_score: int = Field(ge=0, le=100)
    emergency_readiness_label: str
    important_notice: str
    generated_by: str = "WINTERWISE Safety Intelligence"
    simulation_only: bool = True
