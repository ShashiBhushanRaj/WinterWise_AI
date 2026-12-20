
from app.models.user import User
from app.schemas.community import CommunityReportCreate
from app.services.community_service import (
    submit_community_report,
    get_verified_reports,
    get_user_reports,
    moderate_community_report,
)


def create_user(db_session, email, role="traveller"):
    user = User(
        email=email,
        full_name="Test User",
        hashed_password="test-hash",
        role=role,
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user


def create_payload():
    return CommunityReportCreate(
        destination="Manali",
        hazard_type="snowfall",
        severity="high",
        description="Heavy snowfall reported near the destination.",
        latitude=32.2396,
        longitude=77.1887,
    )


def test_new_report_starts_as_pending(db_session):
    user = create_user(db_session, "reporter1@example.com")

    report = submit_community_report(
        db_session,
        user.id,
        create_payload(),
    )

    assert report.id is not None
    assert report.status == "pending"
    assert report.reporter_id == user.id


def test_pending_report_is_not_public(db_session):
    user = create_user(db_session, "reporter2@example.com")

    submit_community_report(
        db_session,
        user.id,
        create_payload(),
    )

    reports = get_verified_reports(db_session)

    assert reports == []


def test_verified_report_is_public(db_session):
    user = create_user(db_session, "reporter3@example.com")
    admin = create_user(
        db_session,
        "admin1@example.com",
        role="admin",
    )

    report = submit_community_report(
        db_session,
        user.id,
        create_payload(),
    )

    moderate_community_report(
        db_session,
        report.id,
        admin.id,
        "verified",
    )

    reports = get_verified_reports(db_session)

    assert len(reports) == 1
    assert reports[0].status == "verified"


def test_user_only_gets_own_reports(db_session):
    user1 = create_user(db_session, "reporter4@example.com")
    user2 = create_user(db_session, "reporter5@example.com")

    submit_community_report(
        db_session,
        user1.id,
        create_payload(),
    )

    submit_community_report(
        db_session,
        user2.id,
        create_payload(),
    )

    reports = get_user_reports(
        db_session,
        reporter_id=user1.id,
    )

    assert len(reports) == 1
    assert reports[0].reporter_id == user1.id


def test_admin_can_reject_report(db_session):
    user = create_user(db_session, "reporter6@example.com")
    admin = create_user(
        db_session,
        "admin2@example.com",
        role="admin",
    )

    report = submit_community_report(
        db_session,
        user.id,
        create_payload(),
    )

    updated = moderate_community_report(
        db_session,
        report.id,
        admin.id,
        "rejected",
    )

    assert updated is not None
    assert updated.status == "rejected"
    assert updated.reviewed_by == admin.id
    assert updated.reviewed_at is not None
