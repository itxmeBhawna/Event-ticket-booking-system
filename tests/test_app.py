from fastapi.testclient import TestClient

from app.infrastructure.database import SessionLocal


def test_health(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_database_session_can_be_opened() -> None:
    with SessionLocal() as session:
        assert session.is_active
