
from sqlalchemy import Column, DateTime, Integer, String

from app.database.base import Base


class WeatherAPIUsage(Base):
    __tablename__ = "weather_api_usage"

    usage_date = Column(String(10), primary_key=True)
    request_count = Column(Integer, nullable=False, default=0)
    successful_requests = Column(Integer, nullable=False, default=0)
    failed_requests = Column(Integer, nullable=False, default=0)
    updated_at = Column(DateTime(timezone=True), nullable=False)
