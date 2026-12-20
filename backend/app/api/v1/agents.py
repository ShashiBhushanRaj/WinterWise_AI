
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.limiter import limiter
from app.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.disruption import DisruptionSimulationRequest
from app.schemas.agents import AgentAnalysisResponse
from app.services.agent_orchestrator import run_trip_intelligence


router = APIRouter(
    prefix="/agents",
    tags=["WINTERWISE AI Agents"],
)


@router.post(
    "/trips/{trip_id}/analyze",
    response_model=AgentAnalysisResponse,
)
@limiter.limit("5/minute")
async def analyze_trip(
    request: Request,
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

    result = await run_trip_intelligence(
        db=db,
        trip_id=trip_id,
        owner_id=current_user.id,
        request=payload,
    )

    if result.get("workflow_status") == "failed":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trip not found.",
        )

    if result.get("disruption") is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Destination not found in this trip.",
        )

    return AgentAnalysisResponse(
        trip_id=trip_id,
        destination_id=payload.destination_id,
        workflow_status="completed",
        agents_executed=result.get("agents_executed", []),
        digital_twin=result["digital_twin"],
        live_risk_assessment=result.get("live_risk"),
        weather_status=result.get(
            "weather_status",
            "Weather assessment unavailable.",
        ),
        disruption_analysis=result.get("disruption"),
        replanning_proposal=result.get("replanning"),
        safety_guide=result.get("safety_guide"),
    )
