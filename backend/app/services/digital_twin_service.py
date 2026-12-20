
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.trip import Trip, Destination
from app.schemas.digital_twin import (
    DigitalTwinEdge,
    DigitalTwinNode,
    DigitalTwinSummary,
    TripDigitalTwinResponse,
)


def build_trip_digital_twin(
    db: Session,
    trip_id: int,
    owner_id: int,
) -> TripDigitalTwinResponse | None:

    statement = (
        select(Trip)
        .where(
            Trip.id == trip_id,
            Trip.owner_id == owner_id,
        )
        .options(
            selectinload(Trip.destinations).selectinload(
                Destination.activities
            )
        )
    )

    trip = db.scalar(statement)

    if trip is None:
        return None

    nodes: list[DigitalTwinNode] = []
    edges: list[DigitalTwinEdge] = []

    traveller_node_id = f"traveller:{trip.owner_id}"
    trip_node_id = f"trip:{trip.id}"

    # Traveller node: intentionally exclude email and other PII.
    nodes.append(
        DigitalTwinNode(
            id=traveller_node_id,
            type="traveller",
            label="Traveller",
            properties={},
        )
    )

    # Trip node.
    nodes.append(
        DigitalTwinNode(
            id=trip_node_id,
            type="trip",
            label=trip.title,
            properties={
                "start_date": (
                    trip.start_date.isoformat()
                    if trip.start_date else None
                ),
                "end_date": (
                    trip.end_date.isoformat()
                    if trip.end_date else None
                ),
                "travellers_count": trip.travellers_count,
                "budget": trip.budget,
                "status": trip.status,
                "is_archived": trip.is_archived,
            },
        )
    )

    edges.append(
        DigitalTwinEdge(
            id=f"edge:{traveller_node_id}:{trip_node_id}",
            source=traveller_node_id,
            target=trip_node_id,
            relationship="PLANS",
        )
    )

    destination_count = 0
    activity_count = 0

    for destination in sorted(
        trip.destinations,
        key=lambda item: item.sequence,
    ):
        destination_node_id = f"destination:{destination.id}"

        nodes.append(
            DigitalTwinNode(
                id=destination_node_id,
                type="destination",
                label=destination.name,
                properties={
                    "country": destination.country,
                    "arrival_date": (
                        destination.arrival_date.isoformat()
                        if destination.arrival_date else None
                    ),
                    "departure_date": (
                        destination.departure_date.isoformat()
                        if destination.departure_date else None
                    ),
                    "latitude": destination.latitude,
                    "longitude": destination.longitude,
                    "sequence": destination.sequence,
                },
            )
        )

        edges.append(
            DigitalTwinEdge(
                id=f"edge:{trip_node_id}:{destination_node_id}",
                source=trip_node_id,
                target=destination_node_id,
                relationship="INCLUDES",
            )
        )

        destination_count += 1

        for activity in destination.activities:
            activity_node_id = f"activity:{activity.id}"

            nodes.append(
                DigitalTwinNode(
                    id=activity_node_id,
                    type="activity",
                    label=activity.name,
                    properties={
                        "description": activity.description,
                        "category": activity.category,
                        "activity_date": (
                            activity.activity_date.isoformat()
                            if activity.activity_date else None
                        ),
                    },
                )
            )

            edges.append(
                DigitalTwinEdge(
                    id=f"edge:{trip_node_id}:{activity_node_id}",
                    source=trip_node_id,
                    target=activity_node_id,
                    relationship="SCHEDULES",
                )
            )

            edges.append(
                DigitalTwinEdge(
                    id=f"edge:{activity_node_id}:{destination_node_id}",
                    source=activity_node_id,
                    target=destination_node_id,
                    relationship="AT_DESTINATION",
                )
            )

            activity_count += 1

    return TripDigitalTwinResponse(
        trip_id=trip.id,
        generated_at=datetime.now(timezone.utc),
        nodes=nodes,
        edges=edges,
        summary=DigitalTwinSummary(
            total_nodes=len(nodes),
            total_edges=len(edges),
            destinations_count=destination_count,
            activities_count=activity_count,
        ),
    )
