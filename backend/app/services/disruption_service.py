
from app.schemas.digital_twin import TripDigitalTwinResponse
from app.schemas.disruption import (
    AffectedActivity,
    DisruptionSimulationRequest,
    DisruptionSimulationResponse,
)


SEVERITY_SCORES = {
    "low": 20,
    "moderate": 40,
    "high": 70,
    "severe": 90,
}


DISRUPTION_ADJUSTMENTS = {
    "snowfall": 10,
    "heavy_rain": 5,
    "dense_fog": 10,
    "extreme_cold": 5,
    "strong_wind": 10,
}


RECOMMENDATIONS = {
    "snowfall": [
        "Check the latest local snowfall and road-condition updates.",
        "Review outdoor activities and consider safer alternatives.",
        "Allow extra travel time and avoid relying on unverified routes.",
    ],
    "heavy_rain": [
        "Check local weather warnings and flood advisories.",
        "Review outdoor activities and exposed travel segments.",
        "Keep alternative indoor activities available.",
    ],
    "dense_fog": [
        "Check visibility and transport operator advisories.",
        "Allow additional travel time.",
        "Avoid assuming that a mapped route is safe under poor visibility.",
    ],
    "extreme_cold": [
        "Review cold-weather clothing and accommodation arrangements.",
        "Check local health and weather advisories.",
        "Consider rescheduling prolonged outdoor activities.",
    ],
    "strong_wind": [
        "Check local wind warnings and transport advisories.",
        "Review exposed outdoor activities.",
        "Consider sheltered alternatives where appropriate.",
    ],
}


def classify_impact(score: int) -> str:
    if score >= 85:
        return "severe"
    if score >= 65:
        return "high"
    if score >= 35:
        return "moderate"
    return "low"


def simulate_disruption_impact(
    digital_twin: TripDigitalTwinResponse,
    request: DisruptionSimulationRequest,
) -> DisruptionSimulationResponse | None:
    destination_node_id = f"destination:{request.destination_id}"

    destination = next(
        (
            node
            for node in digital_twin.nodes
            if node.id == destination_node_id
            and node.type == "destination"
        ),
        None,
    )

    if destination is None:
        return None

    base_score = SEVERITY_SCORES[request.severity]
    adjustment = DISRUPTION_ADJUSTMENTS[request.disruption_type]

    destination_score = min(100, base_score + adjustment)

    affected_activities = []

    # Find activities connected to this destination.
    for edge in digital_twin.edges:
        if (
            edge.relationship != "AT_DESTINATION"
            or edge.target != destination_node_id
        ):
            continue

        activity = next(
            (
                node
                for node in digital_twin.nodes
                if node.id == edge.source
                and node.type == "activity"
            ),
            None,
        )

        if activity is None:
            continue

        activity_score = min(
            100,
            destination_score + 5,
        )

        affected_activities.append(
            AffectedActivity(
                activity_id=int(activity.id.split(":")[1]),
                activity_name=activity.label,
                impact_score=activity_score,
                impact_level=classify_impact(activity_score),
                explanation=(
                    f"This activity is linked to {destination.label}, "
                    f"where a {request.severity} "
                    f"{request.disruption_type.replace('_', ' ')} "
                    "scenario was simulated."
                ),
            )
        )

    return DisruptionSimulationResponse(
        trip_id=digital_twin.trip_id,
        destination_id=request.destination_id,
        destination_name=destination.label,
        disruption_type=request.disruption_type,
        severity=request.severity,
        overall_impact_score=destination_score,
        overall_impact_level=classify_impact(destination_score),
        affected_activities=affected_activities,
        affected_activities_count=len(affected_activities),
        recommendations=RECOMMENDATIONS[request.disruption_type],
    )
