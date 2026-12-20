
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_db, get_current_user
from app.models.user import User

from app.schemas.digital_twin import TripDigitalTwinResponse
from app.services.digital_twin_service import build_trip_digital_twin

from app.schemas.disruption import (
    DisruptionSimulationRequest,
    DisruptionSimulationResponse,
)
from app.services.disruption_service import simulate_disruption_impact


router = APIRouter(
    prefix="/graph",
    tags=["Trip Digital Twin"],
)


# --------------------------------------------------
# GET TRIP DIGITAL TWIN
# --------------------------------------------------

@router.get(
    "/trips/{trip_id}",
    response_model=TripDigitalTwinResponse,
)
def get_trip_digital_twin(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if trip_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid trip ID.",
        )

    digital_twin = build_trip_digital_twin(
        db=db,
        trip_id=trip_id,
        owner_id=current_user.id,
    )

    if digital_twin is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trip not found or you do not have access to it.",
        )

    return digital_twin


# --------------------------------------------------
# POST DISRUPTION SIMULATION
# --------------------------------------------------

@router.post(
    "/trips/{trip_id}/simulate-disruption",
    response_model=DisruptionSimulationResponse,
)
def simulate_trip_disruption(
    trip_id: int,
    payload: DisruptionSimulationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if trip_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid trip ID.",
        )

    digital_twin = build_trip_digital_twin(
        db=db,
        trip_id=trip_id,
        owner_id=current_user.id,
    )

    if digital_twin is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trip not found.",
        )

    result = simulate_disruption_impact(
        digital_twin=digital_twin,
        request=payload,
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Destination not found in this trip.",
        )

    return result
