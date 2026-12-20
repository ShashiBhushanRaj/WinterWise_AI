
from datetime import datetime, timezone

from app.schemas.digital_twin import (
    DigitalTwinEdge,
    DigitalTwinNode,
    DigitalTwinSummary,
    TripDigitalTwinResponse,
)
from app.schemas.disruption import DisruptionSimulationRequest
from app.services.replanning_service import generate_replanning_proposal


def test_severe_snowfall_generates_replanning_proposal():
    twin = TripDigitalTwinResponse(
        trip_id=1,
        generated_at=datetime.now(timezone.utc),
        nodes=[
            DigitalTwinNode(
                id="destination:10",
                type="destination",
                label="Manali",
                properties={},
            ),
            DigitalTwinNode(
                id="activity:20",
                type="activity",
                label="Snow Trek",
                properties={"category": "outdoor"},
            ),
        ],
        edges=[
            DigitalTwinEdge(
                id="edge:1",
                source="activity:20",
                target="destination:10",
                relationship="AT_DESTINATION",
            ),
        ],
        summary=DigitalTwinSummary(
            total_nodes=2,
            total_edges=1,
            destinations_count=1,
            activities_count=1,
        ),
    )

    request = DisruptionSimulationRequest(
        destination_id=10,
        disruption_type="snowfall",
        severity="severe",
    )

    result = generate_replanning_proposal(twin, request)

    assert result is not None
    assert result.requires_traveller_approval is True
    assert result.saved_to_trip is False
    assert result.original_activities_count == 1

    actions = {
        activity.action
        for activity in result.proposed_activities
    }

    assert "postpone" in actions
    assert "replace" in actions


def test_missing_destination_returns_none():
    twin = TripDigitalTwinResponse(
        trip_id=1,
        generated_at=datetime.now(timezone.utc),
        nodes=[],
        edges=[],
        summary=DigitalTwinSummary(
            total_nodes=0,
            total_edges=0,
            destinations_count=0,
            activities_count=0,
        ),
    )

    request = DisruptionSimulationRequest(
        destination_id=999,
        disruption_type="snowfall",
        severity="severe",
    )

    assert generate_replanning_proposal(twin, request) is None
