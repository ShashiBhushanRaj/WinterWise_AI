from datetime import datetime

from pydantic import BaseModel, Field


class RiskFactor(BaseModel):
    name: str
    score: int = Field(ge=0, le=100)
    explanation: str


class HourlyRisk(BaseModel):
    time: datetime
    score: int = Field(ge=0, le=100)
    level: str
    factors: list[RiskFactor]


class WinterRiskResponse(BaseModel):
    latitude: float
    longitude: float
    provider: str = "WINTERWISE Risk Engine"
    fetched_at: datetime
    overall_score: int = Field(ge=0, le=100)
    overall_level: str
    summary: str
    hourly_risks: list[HourlyRisk]
    disclaimer: str = (
        "Weather-based estimates only. Not confirmation of road "
        "conditions, road closures, or travel safety."
    )