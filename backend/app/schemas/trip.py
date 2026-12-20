from datetime import date, datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class ActivityCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=1000)
    activity_date: date | None = None
    category: str = Field(default="general", min_length=2, max_length=50)


class DestinationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    country: str = Field(min_length=2, max_length=100)

    arrival_date: date | None = None
    departure_date: date | None = None

    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    sequence: int = Field(default=1, ge=1, le=100)

    activities: list[ActivityCreate] = Field(default_factory=list, max_length=30)

    @model_validator(mode="after")
    def validate_destination_dates(self):
        if (
            self.arrival_date
            and self.departure_date
            and self.departure_date < self.arrival_date
        ):
            raise ValueError("Destination departure cannot precede arrival.")
        return self


class TripCreate(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=2000)

    start_date: date
    end_date: date

    travellers_count: int = Field(default=1, ge=1, le=50)
    budget: float | None = Field(default=None, gt=0, le=100_000_000)

    destinations: list[DestinationCreate] = Field(
        default_factory=list, max_length=30
    )

    @model_validator(mode="after")
    def validate_trip(self):
        if self.end_date < self.start_date:
            raise ValueError("Trip end date cannot precede start date.")

        for destination in self.destinations:
            if destination.arrival_date:
                if not self.start_date <= destination.arrival_date <= self.end_date:
                    raise ValueError("Destination arrival must be within trip dates.")

            if destination.departure_date:
                if not self.start_date <= destination.departure_date <= self.end_date:
                    raise ValueError("Destination departure must be within trip dates.")

        return self


class TripUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=2000)

    start_date: date | None = None
    end_date: date | None = None

    travellers_count: int | None = Field(default=None, ge=1, le=50)
    budget: float | None = Field(default=None, gt=0, le=100_000_000)

    is_archived: bool | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date and self.end_date:
            if self.end_date < self.start_date:
                raise ValueError("Trip end date cannot precede start date.")
        return self


class ActivityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    activity_date: date | None
    category: str


class DestinationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    country: str
    arrival_date: date | None
    departure_date: date | None
    latitude: float | None
    longitude: float | None
    sequence: int
    activities: list[ActivityResponse]


class TripResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    start_date: date
    end_date: date
    travellers_count: int
    budget: float | None
    status: str
    is_archived: bool
    created_at: datetime
    updated_at: datetime
    destinations: list[DestinationResponse]