
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from fastapi import Request
from app.core.limiter import limiter

from app.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.community import (
    CommunityReportCreate,
    CommunityReportResponse,
    CommunityReportListResponse,
    CommunityModerationRequest,
)
from app.services.community_service import (
    submit_community_report,
    get_verified_reports,
    get_user_reports,
    moderate_community_report,
)


router = APIRouter(
    prefix="/reports",
    tags=["Community Reports"],
)


@router.post(
    "",
    response_model=CommunityReportResponse,
    status_code=status.HTTP_201_CREATED,
)
@limiter.limit("10/minute")
def create_report(
    request: Request,
    payload: CommunityReportCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return submit_community_report(
        db=db,
        reporter_id=current_user.id,
        payload=payload,
    )

@router.get(
    "",
    response_model=CommunityReportListResponse,
)
def list_verified_reports(
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reports = get_verified_reports(db, limit)

    return {
        "total": len(reports),
        "reports": reports,
    }


@router.get(
    "/mine",
    response_model=CommunityReportListResponse,
)
def list_my_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reports = get_user_reports(
        db=db,
        reporter_id=current_user.id,
    )

    return {
        "total": len(reports),
        "reports": reports,
    }


@router.patch(
    "/{report_id}/moderate",
    response_model=CommunityReportResponse,
)
def moderate_report(
    report_id: int,
    payload: CommunityModerationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required.",
        )

    if report_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid report ID.",
        )

    report = moderate_community_report(
        db=db,
        report_id=report_id,
        admin_id=current_user.id,
        new_status=payload.status,
    )

    if report is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found.",
        )

    return report
