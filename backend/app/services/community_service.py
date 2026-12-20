
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.community_report import CommunityReport
from app.schemas.community import CommunityReportCreate


def submit_community_report(
    db: Session,
    reporter_id: int,
    payload: CommunityReportCreate,
) -> CommunityReport:
    report = CommunityReport(
        reporter_id=reporter_id,
        destination=payload.destination,
        hazard_type=payload.hazard_type,
        severity=payload.severity,
        description=payload.description,
        latitude=payload.latitude,
        longitude=payload.longitude,
        status="pending",
        is_active=True,
    )

    db.add(report)
    db.commit()
    db.refresh(report)

    return report


def get_verified_reports(
    db: Session,
    limit: int = 50,
) -> list[CommunityReport]:
    statement = (
        select(CommunityReport)
        .where(
            CommunityReport.status == "verified",
            CommunityReport.is_active.is_(True),
        )
        .order_by(CommunityReport.created_at.desc())
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def get_user_reports(
    db: Session,
    reporter_id: int,
) -> list[CommunityReport]:
    statement = (
        select(CommunityReport)
        .where(CommunityReport.reporter_id == reporter_id)
        .order_by(CommunityReport.created_at.desc())
    )

    return list(db.scalars(statement).all())


def moderate_community_report(
    db: Session,
    report_id: int,
    admin_id: int,
    new_status: str,
) -> CommunityReport | None:
    report = db.scalar(
        select(CommunityReport).where(
            CommunityReport.id == report_id
        )
    )

    if report is None:
        return None

    report.status = new_status
    report.reviewed_by = admin_id
    report.reviewed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(report)

    return report
