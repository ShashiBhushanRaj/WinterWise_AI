from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.dependencies import get_db, get_current_user
from app.models.trip import Trip, Destination, Activity
from app.models.user import User
from app.schemas.trip import TripCreate, TripUpdate, TripResponse


router = APIRouter(prefix="/trips", tags=["Trips"])


def get_owned_trip(
    db: Session,
    trip_id: int,
    user_id: int,
) -> Trip:
    statement = (
        select(Trip)
        .options(
            selectinload(Trip.destinations)
            .selectinload(Destination.activities)
        )
        .where(
            Trip.id == trip_id,
            Trip.owner_id == user_id,
        )
    )

    trip = db.scalars(statement).first()

    if trip is None:
        # Same response for nonexistent and non-owned trips.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trip not found.",
        )

    return trip


@router.post(
    "",
    response_model=TripResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_trip(
    payload: TripCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trip = Trip(
        owner_id=current_user.id,
        title=payload.title,
        description=payload.description,
        start_date=payload.start_date,
        end_date=payload.end_date,
        travellers_count=payload.travellers_count,
        budget=payload.budget,
    )

    for destination_data in payload.destinations:
        destination = Destination(
            name=destination_data.name,
            country=destination_data.country,
            arrival_date=destination_data.arrival_date,
            departure_date=destination_data.departure_date,
            latitude=destination_data.latitude,
            longitude=destination_data.longitude,
            sequence=destination_data.sequence,
        )

        for activity_data in destination_data.activities:
            destination.activities.append(
                Activity(
                    name=activity_data.name,
                    description=activity_data.description,
                    activity_date=activity_data.activity_date,
                    category=activity_data.category,
                )
            )

        trip.destinations.append(destination)

    db.add(trip)
    db.commit()

    return get_owned_trip(db, trip.id, current_user.id)


@router.get("", response_model=list[TripResponse])
def list_my_trips(
    include_archived: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    statement = (
        select(Trip)
        .options(
            selectinload(Trip.destinations)
            .selectinload(Destination.activities)
        )
        .where(Trip.owner_id == current_user.id)
        .order_by(Trip.created_at.desc())
    )

    if not include_archived:
        statement = statement.where(Trip.is_archived.is_(False))

    return list(db.scalars(statement).all())


@router.get("/{trip_id}", response_model=TripResponse)
def get_trip(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_owned_trip(db, trip_id, current_user.id)


@router.patch("/{trip_id}", response_model=TripResponse)
def update_trip(
    trip_id: int,
    payload: TripUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trip = get_owned_trip(db, trip_id, current_user.id)

    updates = payload.model_dump(exclude_unset=True)

    # Validate the final date combination, including unchanged values.
    new_start = updates.get("start_date", trip.start_date)
    new_end = updates.get("end_date", trip.end_date)

    if new_end < new_start:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Trip end date cannot precede start date.",
        )

    for field, value in updates.items():
        setattr(trip, field, value)

    db.commit()

    return get_owned_trip(db, trip.id, current_user.id)


@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trip(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trip = get_owned_trip(db, trip_id, current_user.id)

    db.delete(trip)
    db.commit()

    return None