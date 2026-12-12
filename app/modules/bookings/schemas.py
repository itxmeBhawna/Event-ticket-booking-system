from datetime import UTC, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class BookRequest(BaseModel):
    tickets: int = Field(ge=1)


class BookingResponse(BaseModel):
    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: Decimal
    booking_datetime: datetime
    status: str

    model_config = {"from_attributes": True}

    @field_validator("booking_datetime")
    @classmethod
    def normalize_datetime(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)
