from datetime import UTC, date, datetime, time
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.core.errors import DuplicateEventCodeError, EventNotFoundError
from app.infrastructure.database import get_db
from app.modules.auth.dependencies import require_admin
from app.modules.events.repository import SqlAlchemyEventRepository
from app.modules.events.schemas import (
    AddSeatsRequest,
    EventRequest,
    EventResponse,
)
from app.modules.events.service import EventService


router = APIRouter(prefix="/api/events", tags=["events"])


def get_event_service(db: Session = Depends(get_db)) -> EventService:
    return EventService(SqlAlchemyEventRepository(db))


def resolve_date_range(
    date_from: date | None,
    date_to: date | None,
    start_date: date | None,
    end_date: date | None,
) -> tuple[datetime | None, datetime | None]:
    if date_from and start_date and date_from != start_date:
        raise HTTPException(422, "Conflicting date range values")
    if date_to and end_date and date_to != end_date:
        raise HTTPException(422, "Conflicting date range values")
    resolved_from = date_from or start_date
    resolved_to = date_to or end_date
    if resolved_from and resolved_to and resolved_from > resolved_to:
        raise HTTPException(422, "Date range is inverted")
    return (
        datetime.combine(resolved_from, time.min, UTC) if resolved_from else None,
        datetime.combine(resolved_to, time.max, UTC) if resolved_to else None,
    )


@router.post("", response_model=EventResponse, status_code=201)
def create_event(
    request: EventRequest,
    service: EventService = Depends(get_event_service),
    _: object = Depends(require_admin),
) -> EventResponse:
    try:
        event = service.create(request.model_dump())
    except DuplicateEventCodeError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    return EventResponse.model_validate(event)


@router.get("", response_model=list[EventResponse])
def list_events(
    service: EventService = Depends(get_event_service),
) -> list[EventResponse]:
    return [EventResponse.model_validate(event) for event in service.list_upcoming()]


@router.get("/search", response_model=list[EventResponse])
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    min_price: Decimal | None = Query(default=None, ge=0),
    max_price: Decimal | None = Query(default=None, ge=0),
    service: EventService = Depends(get_event_service),
) -> list[EventResponse]:
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(422, "Price range is inverted")
    date_from_utc, date_to_utc = resolve_date_range(
        date_from,
        date_to,
        start_date,
        end_date,
    )
    events = service.search(
        name,
        venue,
        category,
        date_from_utc,
        date_to_utc,
        min_price,
        max_price,
    )
    return [EventResponse.model_validate(event) for event in events]


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    request: EventRequest,
    service: EventService = Depends(get_event_service),
    _: object = Depends(require_admin),
) -> EventResponse:
    try:
        event = service.update(event_id, request.model_dump())
    except EventNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except DuplicateEventCodeError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    return EventResponse.model_validate(event)


@router.delete("/{event_id}", status_code=204)
def delete_event(
    event_id: int,
    service: EventService = Depends(get_event_service),
    _: object = Depends(require_admin),
) -> Response:
    try:
        service.delete(event_id)
    except EventNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{event_id}/add-seats", response_model=EventResponse)
def add_seats(
    event_id: int,
    request: AddSeatsRequest,
    service: EventService = Depends(get_event_service),
    _: object = Depends(require_admin),
) -> EventResponse:
    try:
        event = service.add_seats(event_id, request.seats)
    except EventNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return EventResponse.model_validate(event)
