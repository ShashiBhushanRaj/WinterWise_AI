
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


HazardType = Literal[
    "snowfall",
    "dense_fog",
    "road_disruption",
    "heavy_rain",
    "extreme_cold",
    "strong_wind",
]

ReportSeverity = Literal[
    "low",
    "moderate",
    "high",
    "severe",
]

ReportStatus = Literal[
    "pending",
    "verified",
    "rejected",
]


class CommunityReportCreate(BaseModel):
    destination: str = Field(min_length=2, max_length=150)
    hazard_type: HazardType
    severity: ReportSeverity
    description: str = Field(min_length=10, max_length=1000)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    @field_validator("destination", "description")
    @classmethod
    def clean_text(cls, value: str) -> str:
        cleaned = " ".join(value.split())

        if not cleaned:
            raise ValueError("This field cannot be empty.")

        return cleaned


class CommunityReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    destination: str
    hazard_type: str
    severity: str
    description: str
    latitude: float
    longitude: float
    status: ReportStatus
    created_at: datetime


class CommunityModerationRequest(BaseModel):
    status: Literal["verified", "rejected"]


class CommunityReportListResponse(BaseModel):
    total: int
    reports: list[CommunityReportResponse]
