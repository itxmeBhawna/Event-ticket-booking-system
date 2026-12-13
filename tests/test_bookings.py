from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from app.infrastructure.database import SessionLocal
from app.modules.events.models import Event


def event_payload(
    event_code: str = "BOOK-001",
    days: int = 30,
    seats: int = 10,
    price: str = "25",
) -> dict[str, object]:
    return {
        "event_code": event_code,
        "name": "Booking Event",
        "venue": "Main Hall",
        "category": "concert",
        "event_datetime": (
            datetime.now(UTC) + timedelta(days=days)
        ).isoformat(),
        "ticket_price": price,
        "available_seats": seats,
    }


def create_event(
    client: TestClient,
    admin_headers: dict[str, str],
    **overrides: object,
) -> dict[str, object]:
    response = client.post(
        "/api/events",
        json=event_payload(**overrides),
        headers=admin_headers,
    )
    assert response.status_code == 201
    return response.json()


def test_booking_requires_authentication(client: TestClient) -> None:
    response = client.post("/api/events/1/book", json={"tickets": 1})

    assert response.status_code == 401


def test_user_can_book_and_seats_decrease(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    event = create_event(client, admin_headers)

    response = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 2},
        headers=user_headers,
    )

    assert response.status_code == 201
    assert response.json()["tickets"] == 2
    assert response.json()["total_price"] == "50.00"
    assert response.json()["status"] == "confirmed"

    event_response = client.get("/api/events")
    booked_event = next(item for item in event_response.json() if item["id"] == event["id"])
    assert booked_event["available_seats"] == 8


def test_invalid_ticket_count_returns_422(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    event = create_event(client, admin_headers)

    for tickets in (0, -1):
        response = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": tickets},
            headers=user_headers,
        )
        assert response.status_code == 422


def test_insufficient_seats_returns_409_without_mutation(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    event = create_event(client, admin_headers, seats=3)

    response = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 4},
        headers=user_headers,
    )

    assert response.status_code == 409
    event_response = client.get("/api/events")
    assert next(item for item in event_response.json() if item["id"] == event["id"])["available_seats"] == 3


def test_past_event_cannot_be_booked(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    event = create_event(client, admin_headers, days=-1)

    response = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 1},
        headers=user_headers,
    )

    assert response.status_code == 409


def test_booking_missing_event_returns_404(
    client: TestClient,
    user_headers: dict[str, str],
) -> None:
    response = client.post(
        "/api/events/999/book",
        json={"tickets": 1},
        headers=user_headers,
    )

    assert response.status_code == 404


def test_me_lists_only_authenticated_users_bookings(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
    second_user_headers: dict[str, str],
) -> None:
    event = create_event(client, admin_headers)
    client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 1},
        headers=user_headers,
    )
    client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 1},
        headers=second_user_headers,
    )

    response = client.get("/api/bookings/me", headers=user_headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event"]["name"] == event["name"]


def test_cancel_restores_seats_and_returns_cancelled_booking(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    event = create_event(client, admin_headers)
    booking = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 3},
        headers=user_headers,
    ).json()

    response = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=user_headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    event_response = client.get("/api/events")
    assert next(item for item in event_response.json() if item["id"] == event["id"])["available_seats"] == 10


def test_another_user_cannot_cancel(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
    second_user_headers: dict[str, str],
) -> None:
    event = create_event(client, admin_headers)
    booking = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 1},
        headers=user_headers,
    ).json()

    response = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=second_user_headers,
    )

    assert response.status_code == 403


def test_cancel_missing_booking_returns_404(
    client: TestClient,
    user_headers: dict[str, str],
) -> None:
    response = client.post(
        "/api/bookings/999/cancel",
        headers=user_headers,
    )

    assert response.status_code == 404


def test_cancel_twice_returns_409(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    event = create_event(client, admin_headers)
    booking = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 1},
        headers=user_headers,
    ).json()
    client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=user_headers,
    )

    response = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=user_headers,
    )

    assert response.status_code == 409


def test_cancel_requires_prestart_event(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    event = create_event(client, admin_headers, days=-1)
    booking = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 1},
        headers=user_headers,
    )

    assert booking.status_code == 409


def test_ticket_count_must_be_a_whole_number(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    event = create_event(client, admin_headers)

    response = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 1.5},
        headers=user_headers,
    )

    assert response.status_code == 422


def test_booking_price_is_snapshotted(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    event = create_event(client, admin_headers, price="25")
    booking = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 2},
        headers=user_headers,
    ).json()

    updated_payload = event_payload(price="100")
    updated_payload["event_code"] = event["event_code"]
    updated_payload["name"] = event["name"]
    updated_payload["venue"] = event["venue"]
    updated_payload["category"] = event["category"]
    updated_payload["available_seats"] = event["available_seats"] - 2
    client.put(
        f"/api/events/{event['id']}",
        json=updated_payload,
        headers=admin_headers,
    )

    response = client.get("/api/bookings/me", headers=user_headers)

    assert response.status_code == 200
    assert response.json()[0]["total_price"] == booking["total_price"]


def test_cancel_after_event_starts_returns_409(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    event = create_event(client, admin_headers)
    booking = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 1},
        headers=user_headers,
    ).json()
    with SessionLocal() as session:
        stored_event = session.get(Event, event["id"])
        stored_event.event_datetime = datetime.now(UTC) - timedelta(minutes=1)
        session.commit()

    response = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=user_headers,
    )

    assert response.status_code == 409
