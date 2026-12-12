from datetime import datetime, timedelta, UTC

from fastapi.testclient import TestClient


def event_payload(
    event_code: str,
    name: str,
    venue: str,
    category: str,
    days: int,
    price: str,
) -> dict[str, object]:
    return {
        "event_code": event_code,
        "name": name,
        "venue": venue,
        "category": category,
        "event_datetime": (datetime.now(UTC) + timedelta(days=days)).isoformat(),
        "ticket_price": price,
        "available_seats": 100,
    }


def seed_events(client: TestClient, headers: dict[str, str]) -> None:
    events = (
        event_payload("EVT-A", "Rock Concert", "Arena One", "concert", 10, "50"),
        event_payload("EVT-B", "Tech Summit", "Arena Two", "conference", 20, "100"),
        event_payload("EVT-C", "Football Cup", "Arena One", "sports", 40, "150"),
    )
    for event in events:
        response = client.post("/api/events", json=event, headers=headers)
        assert response.status_code == 201


def test_list_only_upcoming_events(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    seed_events(client, admin_headers)
    past = event_payload("EVT-OLD", "Past Event", "Old Venue", "concert", -10, "20")
    client.post("/api/events", json=past, headers=admin_headers)

    response = client.get("/api/events")

    assert response.status_code == 200
    assert len(response.json()) == 3
    assert all(item["event_code"] != "EVT-OLD" for item in response.json())


def test_search_combines_name_venue_category_and_price(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    seed_events(client, admin_headers)

    response = client.get(
        "/api/events/search",
        params={
            "name": "Tech",
            "venue": "Arena",
            "category": "conference",
            "min_price": "80",
            "max_price": "120",
        },
    )

    assert response.status_code == 200
    assert [item["event_code"] for item in response.json()] == ["EVT-B"]


def test_search_supports_date_range(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    seed_events(client, admin_headers)
    date_from = (datetime.now(UTC) + timedelta(days=5)).date().isoformat()
    date_to = (datetime.now(UTC) + timedelta(days=25)).date().isoformat()

    response = client.get(
        "/api/events/search",
        params={"date_from": date_from, "date_to": date_to},
    )

    assert response.status_code == 200
    assert {item["event_code"] for item in response.json()} == {"EVT-A", "EVT-B"}


def test_search_supports_alias_date_range(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    seed_events(client, admin_headers)
    date_from = (datetime.now(UTC) + timedelta(days=35)).date().isoformat()
    date_to = (datetime.now(UTC) + timedelta(days=45)).date().isoformat()

    response = client.get(
        "/api/events/search",
        params={"start_date": date_from, "end_date": date_to},
    )

    assert response.status_code == 200
    assert [item["event_code"] for item in response.json()] == ["EVT-C"]


def test_search_rejects_inverted_price_range(client: TestClient) -> None:
    response = client.get(
        "/api/events/search",
        params={"min_price": "100", "max_price": "50"},
    )

    assert response.status_code == 422


def test_search_rejects_inverted_date_range(client: TestClient) -> None:
    response = client.get(
        "/api/events/search",
        params={"date_from": "2027-05-10", "date_to": "2027-05-01"},
    )

    assert response.status_code == 422


def test_search_rejects_conflicting_date_aliases(client: TestClient) -> None:
    response = client.get(
        "/api/events/search",
        params={
            "date_from": "2027-05-01",
            "start_date": "2027-06-01",
        },
    )

    assert response.status_code == 422
