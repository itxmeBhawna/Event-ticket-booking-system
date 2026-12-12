from datetime import UTC, datetime

from app.core.errors import (
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    BookingOwnershipError,
    EventNotFoundError,
    EventStartedError,
    InsufficientSeatsError,
)
from app.modules.bookings.models import Booking, BookingStatus
from app.modules.bookings.repository import BookingRepositoryProtocol
from app.modules.events.models import utc_datetime


class BookingService:
    def __init__(self, repository: BookingRepositoryProtocol) -> None:
        self.repository = repository

    def create(self, event_id: int, user_id: int, tickets: int) -> Booking:
        event = self.repository.get_event(event_id)
        if event is None:
            raise EventNotFoundError("Event not found")
        if utc_datetime(event.event_datetime) <= datetime.now(UTC):
            raise EventStartedError("Event has started or passed")
        if tickets > event.available_seats:
            raise InsufficientSeatsError("Not enough seats available")

        try:
            event.available_seats -= tickets
            booking = self.repository.add(
                Booking(
                    user_id=user_id,
                    event_id=event_id,
                    tickets=tickets,
                    total_price=event.ticket_price * tickets,
                    booking_datetime=datetime.now(UTC),
                    status=BookingStatus.CONFIRMED,
                )
            )
            self.repository.commit()
            return booking
        except Exception:
            self.repository.rollback()
            raise

    def list_for_user(self, user_id: int) -> list[Booking]:
        return self.repository.list_for_user(user_id)

    def cancel(self, booking_id: int, user_id: int) -> Booking:
        booking = self.repository.get_booking(booking_id)
        if booking is None:
            raise BookingNotFoundError("Booking not found")
        if booking.user_id != user_id:
            raise BookingOwnershipError("Booking belongs to another user")
        if booking.status == BookingStatus.CANCELLED:
            raise BookingAlreadyCancelledError("Booking is already cancelled")

        event = self.repository.get_event(booking.event_id)
        if event is None:
            raise EventNotFoundError("Event not found")
        if utc_datetime(event.event_datetime) <= datetime.now(UTC):
            raise EventStartedError("Event has started or passed")

        try:
            event.available_seats += booking.tickets
            booking.status = BookingStatus.CANCELLED
            self.repository.commit()
            return booking
        except Exception:
            self.repository.rollback()
            raise
