from datetime import datetime, timedelta, UTC

from fastapi.testclient import TestClient


def event_payload(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "event_code": "EVT-001",
        "name": "Tech Conference",
        "venue": "Convention Hall",
        "category": "conference",
        "event_datetime": (datetime.now(UTC) + timedelta(days=30)).isoformat(),
        "ticket_price": "49.99",
        "available_seats": 100,
    }
    payload.update(overrides)
    return payload


def test_admin_can_create_event(client: TestClient, admin_headers: dict[str, str]) -> None:
    response = client.post(
        "/api/events",
        json=event_payload(),
        headers=admin_headers,
    )

    assert response.status_code == 201
    assert response.json()["event_code"] == "EVT-001"
    assert response.json()["available_seats"] == 100


def test_create_requires_authentication(client: TestClient) -> None:
    response = client.post("/api/events", json=event_payload())

    assert response.status_code == 401


def test_create_requires_admin(client: TestClient, user_headers: dict[str, str]) -> None:
    response = client.post(
        "/api/events",
        json=event_payload(),
        headers=user_headers,
    )

    assert response.status_code == 403


def test_duplicate_event_code_is_conflict(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    client.post("/api/events", json=event_payload(), headers=admin_headers)

    response = client.post("/api/events", json=event_payload(name="Other"), headers=admin_headers)

    assert response.status_code == 409


def test_create_rejects_negative_seats(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    response = client.post(
        "/api/events",
        json=event_payload(available_seats=-1),
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_create_rejects_negative_price(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    response = client.post(
        "/api/events",
        json=event_payload(ticket_price="-1"),
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_admin_can_update_event(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    created = client.post(
        "/api/events",
        json=event_payload(),
        headers=admin_headers,
    )
    event_id = created.json()["id"]

    response = client.put(
        f"/api/events/{event_id}",
        json=event_payload(name="Updated Conference"),
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Conference"


def test_update_rejects_duplicate_event_code(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    first = client.post(
        "/api/events",
        json=event_payload(),
        headers=admin_headers,
    )
    second = client.post(
        "/api/events",
        json=event_payload(event_code="EVT-002", name="Second"),
        headers=admin_headers,
    )

    response = client.put(
        f"/api/events/{second.json()['id']}",
        json=event_payload(event_code="EVT-001", name="Renamed"),
        headers=admin_headers,
    )

    assert first.status_code == 201
    assert response.status_code == 409


def test_update_missing_event_returns_404(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    response = client.put(
        "/api/events/999",
        json=event_payload(),
        headers=admin_headers,
    )

    assert response.status_code == 404


def test_admin_can_delete_event(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    created = client.post(
        "/api/events",
        json=event_payload(),
        headers=admin_headers,
    )
    event_id = created.json()["id"]

    response = client.delete(
        f"/api/events/{event_id}",
        headers=admin_headers,
    )

    assert response.status_code == 204


def test_delete_missing_event_returns_404(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    response = client.delete("/api/events/999", headers=admin_headers)

    assert response.status_code == 404


def test_admin_can_add_seats(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    created = client.post(
        "/api/events",
        json=event_payload(),
        headers=admin_headers,
    )
    event_id = created.json()["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 50},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["available_seats"] == 150


def test_add_seats_rejects_values_below_one(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    created = client.post(
        "/api/events",
        json=event_payload(),
        headers=admin_headers,
    )

    for seats in (0, -5):
        response = client.post(
            f"/api/events/{created.json()['id']}/add-seats",
            json={"seats": seats},
            headers=admin_headers,
        )
        assert response.status_code == 422


def test_add_seats_requires_admin(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    created = client.post(
        "/api/events",
        json=event_payload(),
        headers=admin_headers,
    )

    response = client.post(
        f"/api/events/{created.json()['id']}/add-seats",
        json={"seats": 50},
        headers=user_headers,
    )

    assert response.status_code == 403
