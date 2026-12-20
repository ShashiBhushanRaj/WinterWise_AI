
from app.schemas.digital_twin import TripDigitalTwinResponse
from app.schemas.disruption import (
    DisruptionSimulationRequest,
)
from app.schemas.replanning import (
    ReplannedActivity,
    ReplanningResponse,
)
from app.services.disruption_service import (
    simulate_disruption_impact,
)


INDOOR_ALTERNATIVES = {
    "snowfall": [
        "Indoor sightseeing",
        "Local cultural experience",
        "Indoor leisure activity",
    ],
    "heavy_rain": [
        "Indoor sightseeing",
        "Museum or cultural visit",
        "Indoor leisure activity",
    ],
    "dense_fog": [
        "Flexible indoor activity",
        "Local cultural experience",
    ],
    "extreme_cold": [
        "Indoor leisure activity",
        "Indoor cultural experience",
    ],
    "strong_wind": [
        "Sheltered indoor activity",
        "Indoor sightseeing",
    ],
}


OUTDOOR_KEYWORDS = {
    "trek",
    "hike",
    "ski",
    "snow",
    "camp",
    "climb",
    "outdoor",
    "paragliding",
    "rafting",
    "sightseeing",
    "walking",
}


def is_outdoor_activity(name: str, category: str | None) -> bool:
    text = f"{name} {category or ''}".lower()

    return any(
        keyword in text
        for keyword in OUTDOOR_KEYWORDS
    )


def generate_replanning_proposal(
    digital_twin: TripDigitalTwinResponse,
    request: DisruptionSimulationRequest,
) -> ReplanningResponse | None:

    impact = simulate_disruption_impact(
        digital_twin=digital_twin,
        request=request,
    )

    if impact is None:
        return None

    destination_id = f"destination:{request.destination_id}"

    affected_ids = {
        activity.activity_id
        for activity in impact.affected_activities
    }

    destination = next(
        node
        for node in digital_twin.nodes
        if node.id == destination_id
    )

    activities = [
        node
        for node in digital_twin.nodes
        if node.type == "activity"
        and any(
            edge.source == node.id
            and edge.target == destination_id
            and edge.relationship == "AT_DESTINATION"
            for edge in digital_twin.edges
        )
    ]

    proposals = []

    for activity in activities:
        activity_id = int(activity.id.split(":")[1])

        if activity_id not in affected_ids:
            proposals.append(
                ReplannedActivity(
                    activity_id=activity_id,
                    activity_name=activity.label,
                    action="keep",
                    reason="No impact was identified by this scenario rule.",
                )
            )
            continue

        category = activity.properties.get("category")

        if is_outdoor_activity(activity.label, category):
            proposals.append(
                ReplannedActivity(
                    activity_id=activity_id,
                    activity_name="Postpone pending local safety checks",
                    original_activity_name=activity.label,
                    action="postpone",
                    reason=(
                        f"This outdoor activity is potentially affected "
                        f"by the simulated {request.severity} "
                        f"{request.disruption_type.replace('_', ' ')}."
                    ),
                )
            )

            if request.severity in {"high", "severe"}:
                alternative = INDOOR_ALTERNATIVES[
                    request.disruption_type
                ][0]

                proposals.append(
                    ReplannedActivity(
                        activity_name=alternative,
                        original_activity_name=activity.label,
                        action="replace",
                        reason=(
                            "Suggested indoor alternative. Its availability "
                            "and suitability must be verified before booking."
                        ),
                        is_suggested_alternative=True,
                    )
                )
        else:
            proposals.append(
                ReplannedActivity(
                    activity_id=activity_id,
                    activity_name=activity.label,
                    action="review",
                    reason=(
                        "Review local conditions and the activity's "
                        "operating status before proceeding."
                    ),
                )
            )

    changes_count = sum(
        item.action != "keep"
        for item in proposals
    )

    summary = (
        f"Generated a proposed itinerary for {destination.label}. "
        f"{changes_count} itinerary entries require review or change. "
        "No booking or saved trip has been modified."
    )

    return ReplanningResponse(
        trip_id=digital_twin.trip_id,
        destination_id=request.destination_id,
        destination_name=destination.label,
        disruption_type=request.disruption_type,
        severity=request.severity,
        original_activities_count=len(activities),
        proposed_activities=proposals,
        changes_count=changes_count,
        summary=summary,
    )
