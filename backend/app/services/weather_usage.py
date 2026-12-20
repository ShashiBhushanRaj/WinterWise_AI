
from datetime import datetime, timezone

from sqlalchemy import text

from app.core.config import get_settings
from app.database.connection import engine


class WeatherQuotaExceeded(Exception):
    pass


def _utc_date():
    return datetime.now(timezone.utc).date().isoformat()


def reserve_weather_request():
    settings = get_settings()
    daily_limit = settings.weather_daily_request_budget

    if daily_limit < 1:
        raise RuntimeError("Weather request budget must be positive.")

    today = _utc_date()
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    statement = text("""
        INSERT INTO weather_api_usage (
            usage_date,
            request_count,
            successful_requests,
            failed_requests,
            updated_at
        )
        VALUES (
            :today,
            1,
            0,
            0,
            :now
        )
        ON CONFLICT(usage_date)
        DO UPDATE SET
            request_count = request_count + 1,
            updated_at = :now
        WHERE request_count < :daily_limit
    """)

    with engine.begin() as connection:
        result = connection.execute(
            statement,
            {
                "today": today,
                "now": now,
                "daily_limit": daily_limit,
            },
        )

        if result.rowcount != 1:
            raise WeatherQuotaExceeded(
                "WINTERWISE daily weather request budget exhausted."
            )


def record_weather_result(success: bool):
    today = _utc_date()
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    column = "successful_requests" if success else "failed_requests"

    # The column name is selected from these two fixed internal values.
    statement = text(f"""
        UPDATE weather_api_usage
        SET {column} = {column} + 1,
            updated_at = :now
        WHERE usage_date = :today
    """)

    with engine.begin() as connection:
        connection.execute(
            statement,
            {"today": today, "now": now},
        )


def get_weather_usage():
    today = _utc_date()
    settings = get_settings()
    daily_limit = settings.weather_daily_request_budget

    with engine.connect() as connection:
        row = connection.execute(
            text("""
                SELECT request_count,
                       successful_requests,
                       failed_requests,
                       updated_at
                FROM weather_api_usage
                WHERE usage_date = :today
            """),
            {"today": today},
        ).mappings().first()

    count = row["request_count"] if row else 0
    percentage = round((count / daily_limit) * 100, 2)

    if percentage >= 100:
        warning = "limit_reached"
    elif percentage >= 95:
        warning = "critical"
    elif percentage >= 85:
        warning = "high"
    elif percentage >= 70:
        warning = "warning"
    else:
        warning = "normal"

    return {
        "date_utc": today,
        "daily_budget": daily_limit,
        "requests_used": count,
        "requests_remaining": max(0, daily_limit - count),
        "usage_percentage": percentage,
        "successful_requests": (
            row["successful_requests"] if row else 0
        ),
        "failed_requests": (
            row["failed_requests"] if row else 0
        ),
        "warning": warning,
        "last_updated": row["updated_at"] if row else None,
    }
