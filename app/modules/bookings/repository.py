from typing import Protocol

from sqlalchemy.orm import Session

from app.modules.bookings.models import Booking
from app.modules.events.models import Event


class BookingRepositoryProtocol(Protocol):
    def get_event(self, event_id: int) -> Event | None: ...
    def get_booking(self, booking_id: int) -> Booking | None: ...
    def list_for_user(self, user_id: int) -> list[Booking]: ...
    def add(self, booking: Booking) -> Booking: ...
    def commit(self) -> None: ...
    def rollback(self) -> None: ...


class SqlAlchemyBookingRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_event(self, event_id: int) -> Event | None:
        return self.db.get(Event, event_id)

    def get_booking(self, booking_id: int) -> Booking | None:
        return self.db.get(Booking, booking_id)

    def list_for_user(self, user_id: int) -> list[Booking]:
        return (
            self.db.query(Booking)
            .filter(Booking.user_id == user_id)
            .order_by(Booking.id.desc())
            .all()
        )

    def add(self, booking: Booking) -> Booking:
        self.db.add(booking)
        return booking

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()
