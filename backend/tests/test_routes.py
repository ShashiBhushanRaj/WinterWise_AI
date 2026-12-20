
from datetime import datetime, timezone

from app.schemas.route import RouteOption, RouteResponse
from app.services.route_service import RouteProviderError


def sample_route():
    return RouteResponse(
        fetched_at=datetime.now(timezone.utc),
        routes=[
            RouteOption(
                distance_m=200000,
                duration_s=18000,
                geometry={
                    "type": "LineString",
                    "coordinates": [
                        [77.19, 32.24],
                        [77.20, 32.25],
                    ],
                },
            )
        ],
    )


def test_route_calculation_success(client, monkeypatch):
    from app.api.v1 import routes

    async def mock_route(**kwargs):
        return sample_route()

    monkeypatch.setattr(routes, "get_route", mock_route)

    response = client.get(
        "/api/v1/routes/calculate",
        params={
            "start_latitude": 32.24,
            "start_longitude": 77.19,
            "end_latitude": 28.61,
            "end_longitude": 77.20,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["provider"] == "OSRM"
    assert len(data["routes"]) == 1
    assert data["routes"][0]["distance_m"] == 200000
    assert data["routes"][0]["geometry"]["type"] == "LineString"


def test_route_invalid_coordinates(client):
    response = client.get(
        "/api/v1/routes/calculate",
        params={
            "start_latitude": 100,
            "start_longitude": 77,
            "end_latitude": 28,
            "end_longitude": 77,
        },
    )

    assert response.status_code == 422


def test_route_identical_start_and_end(client):
    response = client.get(
        "/api/v1/routes/calculate",
        params={
            "start_latitude": 32.24,
            "start_longitude": 77.19,
            "end_latitude": 32.24,
            "end_longitude": 77.19,
        },
    )

    assert response.status_code == 422


def test_route_provider_failure(client, monkeypatch):
    from app.api.v1 import routes

    async def mock_route(**kwargs):
        raise RouteProviderError("Provider unavailable")

    monkeypatch.setattr(routes, "get_route", mock_route)

    response = client.get(
        "/api/v1/routes/calculate",
        params={
            "start_latitude": 32.24,
            "start_longitude": 77.19,
            "end_latitude": 28.61,
            "end_longitude": 77.20,
        },
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Route calculation is temporarily unavailable."
    )
