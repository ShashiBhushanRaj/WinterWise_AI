
from typing import Any, TypedDict

from langgraph.graph import StateGraph, START, END
from sqlalchemy.orm import Session

from app.schemas.digital_twin import TripDigitalTwinResponse
from app.schemas.disruption import (
    DisruptionSimulationRequest,
    DisruptionSimulationResponse,
)
from app.schemas.replanning import ReplanningResponse
from app.schemas.emergency import (
    SafetyGuideRequest,
    SafetyGuideResponse,
)
from app.schemas.risk import WinterRiskResponse

from app.services.digital_twin_service import build_trip_digital_twin
from app.services.risk_service import assess_winter_risk
from app.services.disruption_service import simulate_disruption_impact
from app.services.replanning_service import generate_replanning_proposal
from app.services.emergency_service import generate_safety_guide
from app.services.weather_service import WeatherProviderError
from app.services.weather_usage import WeatherQuotaExceeded


class AgentState(TypedDict, total=False):
    db: Session
    trip_id: int
    owner_id: int
    request: DisruptionSimulationRequest

    digital_twin: TripDigitalTwinResponse
    live_risk: WinterRiskResponse | None
    weather_status: str

    disruption: DisruptionSimulationResponse | None
    replanning: ReplanningResponse | None
    safety_guide: SafetyGuideResponse | None

    workflow_status: str
    agents_executed: list[str]
    error: str


async def digital_twin_agent(state: AgentState) -> dict[str, Any]:
    twin = build_trip_digital_twin(
        db=state["db"],
        trip_id=state["trip_id"],
        owner_id=state["owner_id"],
    )

    if twin is None:
        return {
            "workflow_status": "failed",
            "error": "Trip not found.",
        }

    return {
        "digital_twin": twin,
        "agents_executed": ["digital_twin_agent"],
    }


async def weather_risk_agent(state: AgentState) -> dict[str, Any]:
    twin = state["digital_twin"]
    request = state["request"]

    destination_node = next(
        (
            node
            for node in twin.nodes
            if node.id == f"destination:{request.destination_id}"
            and node.type == "destination"
        ),
        None,
    )

    if destination_node is None:
        return {
            "live_risk": None,
            "weather_status": "Destination coordinates unavailable.",
            "agents_executed": (
                state.get("agents_executed", [])
                + ["weather_risk_agent"]
            ),
        }

    latitude = destination_node.properties.get("latitude")
    longitude = destination_node.properties.get("longitude")

    if latitude is None or longitude is None:
        return {
            "live_risk": None,
            "weather_status": "Destination coordinates unavailable.",
            "agents_executed": (
                state.get("agents_executed", [])
                + ["weather_risk_agent"]
            ),
        }

    try:
        risk = await assess_winter_risk(
            latitude=float(latitude),
            longitude=float(longitude),
            forecast_days=3,
        )

        weather_status = "Live weather risk assessment completed."

    except WeatherQuotaExceeded:
        risk = None
        weather_status = "Weather request budget exhausted."

    except WeatherProviderError:
        risk = None
        weather_status = "Weather provider temporarily unavailable."

    except (TypeError, ValueError):
        risk = None
        weather_status = "Invalid destination coordinates."

    return {
        "live_risk": risk,
        "weather_status": weather_status,
        "agents_executed": (
            state.get("agents_executed", [])
            + ["weather_risk_agent"]
        ),
    }


async def simulation_agent(state: AgentState) -> dict[str, Any]:
    result = simulate_disruption_impact(
        digital_twin=state["digital_twin"],
        request=state["request"],
    )

    return {
        "disruption": result,
        "agents_executed": (
            state.get("agents_executed", [])
            + ["simulation_agent"]
        ),
    }


async def replanning_agent(state: AgentState) -> dict[str, Any]:
    result = generate_replanning_proposal(
        digital_twin=state["digital_twin"],
        request=state["request"],
    )

    return {
        "replanning": result,
        "agents_executed": (
            state.get("agents_executed", [])
            + ["replanning_agent"]
        ),
    }


async def safety_agent(state: AgentState) -> dict[str, Any]:
    request = state["request"]

    safety_request = SafetyGuideRequest(
        destination_id=request.destination_id,
        hazard_type=request.disruption_type,
        severity=request.severity,
    )

    result = generate_safety_guide(
        digital_twin=state["digital_twin"],
        request=safety_request,
    )

    return {
        "safety_guide": result,
        "agents_executed": (
            state.get("agents_executed", [])
            + ["safety_agent"]
        ),
    }


def route_after_digital_twin(state: AgentState) -> str:
    if state.get("workflow_status") == "failed":
        return "stop"

    return "continue"


def build_agent_workflow():
    workflow = StateGraph(AgentState)

    workflow.add_node(
        "digital_twin_agent",
        digital_twin_agent,
    )

    workflow.add_node(
        "weather_risk_agent",
        weather_risk_agent,
    )

    workflow.add_node(
        "simulation_agent",
        simulation_agent,
    )

    workflow.add_node(
        "replanning_agent",
        replanning_agent,
    )

    workflow.add_node(
        "safety_agent",
        safety_agent,
    )

    workflow.add_edge(START, "digital_twin_agent")

    workflow.add_conditional_edges(
        "digital_twin_agent",
        route_after_digital_twin,
        {
            "continue": "weather_risk_agent",
            "stop": END,
        },
    )

    workflow.add_edge(
        "weather_risk_agent",
        "simulation_agent",
    )

    workflow.add_edge(
        "simulation_agent",
        "replanning_agent",
    )

    workflow.add_edge(
        "replanning_agent",
        "safety_agent",
    )

    workflow.add_edge("safety_agent", END)

    return workflow.compile()


agent_workflow = build_agent_workflow()


async def run_trip_intelligence(
    db: Session,
    trip_id: int,
    owner_id: int,
    request: DisruptionSimulationRequest,
) -> AgentState:

    initial_state: AgentState = {
        "db": db,
        "trip_id": trip_id,
        "owner_id": owner_id,
        "request": request,
        "agents_executed": [],
    }

    return await agent_workflow.ainvoke(initial_state)
