
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.emergency import (
    SafetyGuideRequest,
    SafetyGuideResponse,
)
from app.services.digital_twin_service import build_trip_digital_twin
from app.services.emergency_service import generate_safety_guide


router = APIRouter(
    prefix="/emergency",
    tags=["Emergency & Safety Intelligence"],
)


@router.post(
    "/trips/{trip_id}/safety-guide",
    response_model=SafetyGuideResponse,
)
def get_safety_guide(
    trip_id: int,
    payload: SafetyGuideRequest,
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

    result = generate_safety_guide(
        digital_twin=digital_twin,
        request=payload,
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Destination not found in this trip.",
        )

    return result
