from typing import TypedDict, Optional


class WinterWiseState(TypedDict, total=False):
    # inputs
    trip: dict
    scenario: dict
    disruption_id: str
    catalog: list
    weather_path: str
    approved: Optional[bool]      # None = abhi user ne jawab nahi diya

    # har step ka output
    weather: dict
    injection: Optional[dict]
    route_risk: dict
    impact: dict
    revised: dict
    comparison: dict
    explanation: str

    # control
    status: str                   # error / awaiting_approval / committed / rejected
    errors: list