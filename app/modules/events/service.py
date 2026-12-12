from datetime import UTC, datetime
from decimal import Decimal

from app.core.errors import (
    DuplicateEventCodeError,
    EventNotFoundError,
)
from app.modules.events.models import Event, utc_datetime
from app.modules.events.repository import EventRepositoryProtocol


class EventService:
    def __init__(self, repository: EventRepositoryProtocol) -> None:
        self.repository = repository

    def create(self, data: dict) -> Event:
        code = str(data["event_code"]).strip()
        if self.repository.find_by_code(code):
            raise DuplicateEventCodeError("Event code already exists")
        data = {**data, "event_code": code}
        data["event_datetime"] = utc_datetime(data["event_datetime"])
        return self.repository.add(Event(**data))

    def list_upcoming(self) -> list[Event]:
        now = datetime.now(UTC)
        return sorted(
            (
                event
                for event in self.repository.list_all()
                if utc_datetime(event.event_datetime) >= now
            ),
            key=lambda event: utc_datetime(event.event_datetime),
        )

    def search(
        self,
        name: str | None,
        venue: str | None,
        category: str | None,
        date_from: datetime | None,
        date_to: datetime | None,
        min_price: Decimal | None,
        max_price: Decimal | None,
    ) -> list[Event]:
        events = self.list_upcoming()
        filtered = []
        for event in events:
            if name and name.lower() not in event.name.lower():
                continue
            if venue and venue.lower() not in event.venue.lower():
                continue
            if category and category.lower() not in event.category.lower():
                continue
            event_time = utc_datetime(event.event_datetime)
            if date_from and event_time < date_from:
                continue
            if date_to and event_time > date_to.replace(
                hour=23,
                minute=59,
                second=59,
                microsecond=999999,
            ):
                continue
            if min_price is not None and event.ticket_price < min_price:
                continue
            if max_price is not None and event.ticket_price > max_price:
                continue
            filtered.append(event)
        return filtered

    def update(self, event_id: int, data: dict) -> Event:
        event = self.repository.get(event_id)
        if event is None:
            raise EventNotFoundError("Event not found")
        code = str(data["event_code"]).strip()
        existing = self.repository.find_by_code(code)
        if existing is not None and existing.id != event_id:
            raise DuplicateEventCodeError("Event code already exists")
        data["event_code"] = code
        data["event_datetime"] = utc_datetime(data["event_datetime"])
        for field, value in data.items():
            setattr(event, field, value)
        return self.repository.update(event)

    def delete(self, event_id: int) -> None:
        event = self.repository.get(event_id)
        if event is None:
            raise EventNotFoundError("Event not found")
        self.repository.delete(event)

    def add_seats(self, event_id: int, seats: int) -> Event:
        event = self.repository.get(event_id)
        if event is None:
            raise EventNotFoundError("Event not found")
        event.available_seats += seats
        return self.repository.update(event)
