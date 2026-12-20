
from datetime import datetime, timezone

from app.schemas.digital_twin import (
    DigitalTwinEdge,
    DigitalTwinNode,
    DigitalTwinSummary,
    TripDigitalTwinResponse,
)
from app.schemas.emergency import SafetyGuideRequest
from app.services.emergency_service import generate_safety_guide


def make_digital_twin():
    return TripDigitalTwinResponse(
        trip_id=1,
        generated_at=datetime.now(timezone.utc),
        nodes=[
            DigitalTwinNode(
                id="destination:10",
                type="destination",
                label="Manali",
                properties={},
            ),
        ],
        edges=[],
        summary=DigitalTwinSummary(
            total_nodes=1,
            total_edges=0,
            destinations_count=1,
            activities_count=0,
        ),
    )


def test_snowfall_safety_guide():
    request = SafetyGuideRequest(
        destination_id=10,
        hazard_type="snowfall",
        severity="severe",
    )

    result = generate_safety_guide(
        make_digital_twin(),
        request,
    )

    assert result is not None
    assert result.destination_name == "Manali"
    assert result.hazard_type == "snowfall"
    assert len(result.immediate_actions) > 0
    assert len(result.preparation_checklist) > 0
    assert result.simulation_only is True


def test_unknown_destination_returns_none():
    request = SafetyGuideRequest(
        destination_id=999,
        hazard_type="general",
        severity="moderate",
    )

    result = generate_safety_guide(
        make_digital_twin(),
        request,
    )

    assert result is None


def test_safety_guide_includes_emergency_preparation():
    request = SafetyGuideRequest(
        destination_id=10,
        hazard_type="general",
        severity="moderate",
    )

    result = generate_safety_guide(
        make_digital_twin(),
        request,
    )

    assert result is not None

    checklist_titles = [
        item.title for item in result.preparation_checklist
    ]

    assert "Save emergency contacts" in checklist_titles
    assert "Share your itinerary" in checklist_titles
    assert "Check official updates" in checklist_titles
