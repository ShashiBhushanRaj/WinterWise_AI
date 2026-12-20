
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.disruption import DisruptionSimulationRequest
from app.schemas.replanning import ReplanningResponse
from app.services.digital_twin_service import build_trip_digital_twin
from app.services.replanning_service import generate_replanning_proposal


router = APIRouter(
    prefix="/itinerary",
    tags=["Autonomous Replanning"],
)


@router.post(
    "/trips/{trip_id}/replan",
    response_model=ReplanningResponse,
)
def replan_trip(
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

    result = generate_replanning_proposal(
        digital_twin=digital_twin,
        request=payload,
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Destination not found in this trip.",
        )

    return result
