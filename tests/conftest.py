import os

os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.infrastructure.database import Base, engine
from app.infrastructure.database import SessionLocal
from app.modules.auth.models import User, UserRole


@pytest.fixture
def client() -> TestClient:
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as test_client:
        yield test_client
    Base.metadata.drop_all(bind=engine)


def _auth_headers(client: TestClient, username: str, role: UserRole) -> dict[str, str]:
    email = f"{username}@example.com"
    client.post(
        "/api/auth/register",
        json={
            "email": email,
            "username": username,
            "password": "securepass",
        },
    )
    with SessionLocal() as session:
        user = session.query(User).filter_by(username=username).one()
        user.role = role
        session.commit()
    login = client.post(
        "/api/auth/login",
        json={"identifier": username, "password": "securepass"},
    )
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


@pytest.fixture
def admin_headers(client: TestClient) -> dict[str, str]:
    return _auth_headers(client, "admin", UserRole.ADMIN)


@pytest.fixture
def user_headers(client: TestClient) -> dict[str, str]:
    return _auth_headers(client, "user", UserRole.USER)


@pytest.fixture
def second_user_headers(client: TestClient) -> dict[str, str]:
    return _auth_headers(client, "second", UserRole.USER)
