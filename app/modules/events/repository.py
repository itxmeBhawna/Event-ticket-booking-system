from typing import Protocol

from sqlalchemy.orm import Session

from app.modules.events.models import Event


class EventRepositoryProtocol(Protocol):
    def add(self, event: Event) -> Event: ...
    def get(self, event_id: int) -> Event | None: ...
    def find_by_code(self, event_code: str) -> Event | None: ...
    def list_all(self) -> list[Event]: ...
    def update(self, event: Event) -> Event: ...
    def delete(self, event: Event) -> None: ...


class SqlAlchemyEventRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, event: Event) -> Event:
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event

    def get(self, event_id: int) -> Event | None:
        return self.db.get(Event, event_id)

    def find_by_code(self, event_code: str) -> Event | None:
        return self.db.query(Event).filter(
            Event.event_code == event_code.strip()
        ).first()

    def list_all(self) -> list[Event]:
        return self.db.query(Event).all()

    def update(self, event: Event) -> Event:
        self.db.commit()
        self.db.refresh(event)
        return event

    def delete(self, event: Event) -> None:
        self.db.delete(event)
        self.db.commit()
