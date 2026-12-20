
from pydantic import BaseModel

from app.schemas.digital_twin import TripDigitalTwinResponse
from app.schemas.disruption import DisruptionSimulationResponse
from app.schemas.replanning import ReplanningResponse
from app.schemas.emergency import SafetyGuideResponse
from app.schemas.risk import WinterRiskResponse


class AgentAnalysisResponse(BaseModel):
    trip_id: int
    destination_id: int

    workflow_status: str
    agents_executed: list[str]

    digital_twin: TripDigitalTwinResponse

    live_risk_assessment: WinterRiskResponse | None = None
    weather_status: str

    disruption_analysis: DisruptionSimulationResponse | None = None
    replanning_proposal: ReplanningResponse | None = None
    safety_guide: SafetyGuideResponse | None = None

    requires_traveller_approval: bool = True

    disclaimer: str = (
        "Risk assessments depend on available weather data. "
        "Disruption scenarios are simulations and do not verify "
        "actual road conditions, closures, or emergency-service availability."
    )
