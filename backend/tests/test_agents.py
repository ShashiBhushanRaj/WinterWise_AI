
from app.services.agent_orchestrator import (
    agent_workflow,
    route_after_digital_twin,
)


def test_agent_workflow_compiles():
    assert agent_workflow is not None


def test_agent_workflow_has_expected_nodes():
    graph = agent_workflow.get_graph()

    expected_nodes = {
        "digital_twin_agent",
        "weather_risk_agent",
        "simulation_agent",
        "replanning_agent",
        "safety_agent",
    }

    assert expected_nodes.issubset(set(graph.nodes.keys()))


def test_missing_trip_stops_workflow():
    state = {
        "workflow_status": "failed",
        "error": "Trip not found.",
    }

    assert route_after_digital_twin(state) == "stop"


def test_valid_trip_continues_workflow():
    state = {
        "workflow_status": "completed",
    }

    assert route_after_digital_twin(state) == "continue"
