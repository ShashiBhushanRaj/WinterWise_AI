
from datetime import datetime, timezone
from typing import Any

import httpx

from app.schemas.route import RouteOption, RouteResponse


OSRM_URL = "https://router.project-osrm.org/route/v1/driving"


class RouteProviderError(Exception):
    pass


async def get_route(
    start_latitude: float,
    start_longitude: float,
    end_latitude: float,
    end_longitude: float,
) -> RouteResponse:

    coordinates = (
        f"{start_longitude},{start_latitude};"
        f"{end_longitude},{end_latitude}"
    )

    url = f"{OSRM_URL}/{coordinates}"

    params = {
        "alternatives": "true",
        "overview": "full",
        "geometries": "geojson",
        "steps": "false",
    }

    headers = {
        "User-Agent": "WINTERWISE/1.0 (winter travel research prototype)"
    }

    timeout = httpx.Timeout(15.0, connect=5.0)

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(
                url,
                params=params,
                headers=headers,
            )
            response.raise_for_status()
            payload: dict[str, Any] = response.json()

    except httpx.TimeoutException as exc:
        raise RouteProviderError(
            "Route provider timed out."
        ) from exc

    except httpx.HTTPStatusError as exc:
        raise RouteProviderError(
            "Route provider returned an unsuccessful response."
        ) from exc

    except httpx.RequestError as exc:
        raise RouteProviderError(
            "Could not connect to route provider."
        ) from exc

    except ValueError as exc:
        raise RouteProviderError(
            "Route provider returned invalid JSON."
        ) from exc

    try:
        if payload.get("code") != "Ok":
            raise RouteProviderError(
                "No route could be found between these locations."
            )

        provider_routes = payload["routes"]

        if not provider_routes:
            raise RouteProviderError(
                "No route options were returned."
            )

        routes = []

        for item in provider_routes:
            geometry = item["geometry"]

            if (
                geometry.get("type") != "LineString"
                or not geometry.get("coordinates")
            ):
                raise ValueError("Invalid route geometry.")

            routes.append(
                RouteOption(
                    distance_m=float(item["distance"]),
                    duration_s=float(item["duration"]),
                    geometry=geometry,
                )
            )

        return RouteResponse(
            fetched_at=datetime.now(timezone.utc),
            routes=routes,
        )

    except (KeyError, TypeError, ValueError) as exc:
        raise RouteProviderError(
            "Route provider returned an unexpected response."
        ) from exc
