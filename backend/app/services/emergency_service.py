
from app.schemas.digital_twin import TripDigitalTwinResponse
from app.schemas.emergency import (
    EmergencyAction,
    SafetyChecklistItem,
    SafetyGuideRequest,
    SafetyGuideResponse,
)


GENERAL_ACTIONS = [
    EmergencyAction(
        situation="Immediate danger",
        action=(
            "Move away from the immediate hazard if you can do so safely. "
            "Contact the local emergency services and follow official "
            "instructions."
        ),
    ),
    EmergencyAction(
        situation="Unable to continue travelling",
        action=(
            "Move to a safe, sheltered location if possible. Inform your "
            "travel companions and a trusted contact. Do not attempt "
            "an unsafe route."
        ),
    ),
    EmergencyAction(
        situation="Medical emergency",
        action=(
            "Seek qualified medical assistance immediately. Share your "
            "location and relevant medical information with responders."
        ),
    ),
]


HAZARD_ACTIONS = {
    "snowfall": [
        EmergencyAction(
            situation="Heavy snowfall",
            action=(
                "Avoid unnecessary travel during severe conditions. "
                "Follow local weather and road authority advisories."
            ),
        ),
        EmergencyAction(
            situation="Stranded in snow",
            action=(
                "Seek a safe sheltered place, conserve warmth and battery, "
                "and contact emergency services if you are in danger."
            ),
        ),
    ],
    "heavy_rain": [
        EmergencyAction(
            situation="Flooding or waterlogged roads",
            action=(
                "Never walk or drive through floodwater. Move to higher "
                "ground when necessary and follow official evacuation advice."
            ),
        ),
    ],
    "dense_fog": [
        EmergencyAction(
            situation="Very poor visibility",
            action=(
                "Delay non-essential travel. Follow transport operator "
                "instructions and do not rely on map navigation alone."
            ),
        ),
    ],
    "extreme_cold": [
        EmergencyAction(
            situation="Extreme cold exposure",
            action=(
                "Move to a warm sheltered place, replace wet clothing "
                "with dry layers, and seek medical assistance if symptoms "
                "of hypothermia occur."
            ),
        ),
    ],
    "strong_wind": [
        EmergencyAction(
            situation="Strong winds",
            action=(
                "Stay away from trees, unstable structures and exposed "
                "areas. Follow local warnings and shelter instructions."
            ),
        ),
    ],
    "general": [],
}


def build_preparation_checklist(
    hazard_type: str,
) -> list[SafetyChecklistItem]:
    checklist = [
        SafetyChecklistItem(
            title="Save emergency contacts",
            description=(
                "Save the locally applicable emergency number and "
                "a trusted travel companion's contact details."
            ),
            priority="critical",
        ),
        SafetyChecklistItem(
            title="Share your itinerary",
            description=(
                "Share your planned route, accommodation and expected "
                "arrival time with a trusted person."
            ),
            priority="high",
        ),
        SafetyChecklistItem(
            title="Prepare essential supplies",
            description=(
                "Carry drinking water, food, warm clothing, a first-aid "
                "kit, a flashlight and a power bank."
            ),
            priority="high",
        ),
        SafetyChecklistItem(
            title="Check medical readiness",
            description=(
                "Carry necessary prescribed medication and know how "
                "to access qualified medical assistance."
            ),
            priority="medium",
        ),
        SafetyChecklistItem(
            title="Check official updates",
            description=(
                "Review current weather warnings, transport advisories "
                "and local authority instructions before departure."
            ),
            priority="critical",
        ),
    ]

    hazard_specific = {
        "snowfall": SafetyChecklistItem(
            title="Prepare for snow conditions",
            description=(
                "Check suitable winter clothing, footwear, traction "
                "equipment and local winter travel guidance."
            ),
            priority="high",
        ),
        "heavy_rain": SafetyChecklistItem(
            title="Prepare for heavy rain",
            description=(
                "Check flood advisories and keep waterproof clothing "
                "and essential items protected."
            ),
            priority="high",
        ),
        "dense_fog": SafetyChecklistItem(
            title="Prepare for reduced visibility",
            description=(
                "Check transport updates and allow for delays. "
                "Avoid unnecessary journeys in poor visibility."
            ),
            priority="high",
        ),
        "extreme_cold": SafetyChecklistItem(
            title="Prepare for extreme cold",
            description=(
                "Pack layered insulated clothing and confirm access "
                "to warm shelter."
            ),
            priority="high",
        ),
        "strong_wind": SafetyChecklistItem(
            title="Prepare for strong winds",
            description=(
                "Check local wind warnings and avoid exposed activities "
                "when conditions are unsafe."
            ),
            priority="high",
        ),
    }

    if hazard_type in hazard_specific:
        checklist.append(hazard_specific[hazard_type])

    return checklist


def generate_safety_guide(
    digital_twin: TripDigitalTwinResponse,
    request: SafetyGuideRequest,
) -> SafetyGuideResponse | None:
    destination_id = f"destination:{request.destination_id}"

    destination = next(
        (
            node
            for node in digital_twin.nodes
            if node.id == destination_id
            and node.type == "destination"
        ),
        None,
    )

    if destination is None:
        return None

    actions = (
        GENERAL_ACTIONS + HAZARD_ACTIONS[request.hazard_type]
    )

    checklist = build_preparation_checklist(
        request.hazard_type
    )

    # This measures checklist coverage, not actual physical safety.
    completed_coverage = min(
        100,
        len(checklist) * 15,
    )

    readiness_labels = (
        "Needs preparation"
        if completed_coverage < 60
        else "Preparation checklist generated"
    )

    return SafetyGuideResponse(
        trip_id=digital_twin.trip_id,
        destination_id=request.destination_id,
        destination_name=destination.label,
        hazard_type=request.hazard_type,
        severity=request.severity,
        immediate_actions=actions,
        preparation_checklist=checklist,
        emergency_readiness_score=completed_coverage,
        emergency_readiness_label=readiness_labels,
        important_notice=(
            "This is general preparedness guidance, not live emergency "
            "monitoring or professional medical advice. In an emergency, "
            "contact local emergency services and follow official "
            "instructions."
        ),
    )
