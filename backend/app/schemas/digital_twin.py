
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class DigitalTwinNode(BaseModel):
    id: str
    type: Literal["traveller", "trip", "destination", "activity"]
    label: str
    properties: dict[str, Any] = Field(default_factory=dict)


class DigitalTwinEdge(BaseModel):
    id: str
    source: str
    target: str
    relationship: Literal[
        "PLANS",
        "INCLUDES",
        "SCHEDULES",
        "AT_DESTINATION",
    ]


class DigitalTwinSummary(BaseModel):
    total_nodes: int
    total_edges: int
    destinations_count: int
    activities_count: int


class TripDigitalTwinResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    trip_id: int
    generated_at: datetime
    nodes: list[DigitalTwinNode]
    edges: list[DigitalTwinEdge]
    summary: DigitalTwinSummary
