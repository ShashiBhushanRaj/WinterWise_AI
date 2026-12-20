
from datetime import datetime, timezone

from app.schemas.digital_twin import (
    DigitalTwinEdge,
    DigitalTwinNode,
    DigitalTwinSummary,
    TripDigitalTwinResponse,
)
from app.schemas.disruption import DisruptionSimulationRequest
from app.services.disruption_service import simulate_disruption_impact


def create_test_digital_twin():
    return TripDigitalTwinResponse(
        trip_id=1,
        generated_at=datetime.now(timezone.utc),
        nodes=[
            DigitalTwinNode(
                id="traveller:1",
                type="traveller",
                label="Traveller",
                properties={},
            ),
            DigitalTwinNode(
                id="trip:1",
                type="trip",
                label="Winter Trip",
                properties={},
            ),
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
                properties={},
            ),
        ],
        edges=[
            DigitalTwinEdge(
                id="edge:1",
                source="trip:1",
                target="destination:10",
                relationship="INCLUDES",
            ),
            DigitalTwinEdge(
                id="edge:2",
                source="activity:20",
                target="destination:10",
                relationship="AT_DESTINATION",
            ),
        ],
        summary=DigitalTwinSummary(
            total_nodes=4,
            total_edges=2,
            destinations_count=1,
            activities_count=1,
        ),
    )


def test_severe_snowfall_identifies_affected_activity():
    twin = create_test_digital_twin()

    request = DisruptionSimulationRequest(
        destination_id=10,
        disruption_type="snowfall",
        severity="severe",
    )

    result = simulate_disruption_impact(twin, request)

    assert result is not None
    assert result.overall_impact_score == 100
    assert result.overall_impact_level == "severe"
    assert result.affected_activities_count == 1
    assert result.affected_activities[0].activity_name == "Snow Trek"


def test_unknown_destination_returns_none():
    twin = create_test_digital_twin()

    request = DisruptionSimulationRequest(
        destination_id=999,
        disruption_type="dense_fog",
        severity="high",
    )

    result = simulate_disruption_impact(twin, request)

    assert result is None


def test_simulation_is_explicitly_marked():
    twin = create_test_digital_twin()

    request = DisruptionSimulationRequest(
        destination_id=10,
        disruption_type="extreme_cold",
        severity="moderate",
    )

    result = simulate_disruption_impact(twin, request)

    assert result is not None
    assert result.simulation_only is True
