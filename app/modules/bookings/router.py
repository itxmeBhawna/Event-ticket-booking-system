from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.errors import (
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    BookingOwnershipError,
    EventNotFoundError,
    EventStartedError,
    InsufficientSeatsError,
)
from app.infrastructure.database import get_db
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.models import User
from app.modules.bookings.repository import SqlAlchemyBookingRepository
from app.modules.bookings.schemas import BookRequest, BookingResponse
from app.modules.bookings.service import BookingService


router = APIRouter(tags=["bookings"])


def get_booking_service(db: Session = Depends(get_db)) -> BookingService:
    return BookingService(SqlAlchemyBookingRepository(db))


@router.post(
    "/api/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=201,
)
def book_event(
    event_id: int,
    request: BookRequest,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
) -> BookingResponse:
    try:
        booking = service.create(event_id, user.id, request.tickets)
    except EventNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except (InsufficientSeatsError, EventStartedError) as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    return BookingResponse.model_validate(booking)


@router.get("/api/bookings/me", response_model=list[BookingResponse])
def list_my_bookings(
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
) -> list[BookingResponse]:
    bookings = service.list_for_user(user.id)
    return [BookingResponse.model_validate(booking) for booking in bookings]


@router.post(
    "/api/bookings/{booking_id}/cancel",
    response_model=BookingResponse,
)
def cancel_booking(
    booking_id: int,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
) -> BookingResponse:
    try:
        booking = service.cancel(booking_id, user.id)
    except BookingNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except BookingOwnershipError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except (BookingAlreadyCancelledError, EventStartedError) as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except EventNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return BookingResponse.model_validate(booking)
