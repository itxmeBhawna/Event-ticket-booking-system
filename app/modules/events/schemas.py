from datetime import UTC, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


def normalize_datetime(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


class EventRequest(BaseModel):
    event_code: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=255)
    venue: str = Field(min_length=1, max_length=255)
    category: str = Field(min_length=1, max_length=100)
    event_datetime: datetime
    ticket_price: Decimal = Field(ge=0)
    available_seats: int = Field(ge=0)

    @field_validator("event_datetime")
    @classmethod
    def normalize_event_datetime(cls, value: datetime) -> datetime:
        return normalize_datetime(value)


class EventResponse(BaseModel):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    event_datetime: datetime
    ticket_price: Decimal
    available_seats: int

    model_config = {"from_attributes": True}

    @field_validator("event_datetime")
    @classmethod
    def normalize_event_datetime(cls, value: datetime) -> datetime:
        return normalize_datetime(value)


class AddSeatsRequest(BaseModel):
    seats: int = Field(ge=1)
