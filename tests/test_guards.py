from datetime import timedelta

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.modules.auth.dependencies import get_current_user, require_admin
from app.modules.auth.models import User, UserRole
from app.main import app as main_app
from app.infrastructure.database import SessionLocal
from app.modules.auth.security import JwtProvider
from app.core.config import get_settings


guard_app = FastAPI()
main_app.mount("/test", guard_app)


@guard_app.get("/protected")
def protected(user: User = Depends(get_current_user)) -> dict[str, str]:
    return {"username": user.username}


@guard_app.get("/admin")
def admin(user: User = Depends(require_admin)) -> dict[str, str]:
    return {"username": user.username}


def test_protected_route_accepts_valid_token(client: TestClient) -> None:
    registration = client.post(
        "/api/auth/register",
        json={
            "email": "guard@example.com",
            "username": "guard",
            "password": "securepass",
        },
    )
    login = client.post(
        "/api/auth/login",
        json={"identifier": "guard@example.com", "password": "securepass"},
    )
    token = login.json()["access_token"]

    response = client.get(
        "/test/protected",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert registration.status_code == 201
    assert response.status_code == 200
    assert response.json() == {"username": "guard"}


def test_protected_route_rejects_missing_token(client: TestClient) -> None:
    response = client.get("/test/protected")

    assert response.status_code == 401


def test_protected_route_rejects_malformed_token(client: TestClient) -> None:
    response = client.get(
        "/test/protected",
        headers={"Authorization": "Bearer not-a-jwt"},
    )

    assert response.status_code == 401


def test_protected_route_rejects_expired_token(client: TestClient) -> None:
    settings = get_settings()
    provider = JwtProvider(settings.jwt_secret_key, settings.jwt_algorithm)
    token = provider.create_access_token("999", timedelta(minutes=-1))

    response = client.get(
        "/test/protected",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_admin_route_rejects_non_admin(client: TestClient) -> None:
    client.post(
        "/api/auth/register",
        json={
            "email": "user@example.com",
            "username": "standard",
            "password": "securepass",
        },
    )
    login = client.post(
        "/api/auth/login",
        json={"identifier": "standard", "password": "securepass"},
    )
    token = login.json()["access_token"]

    response = client.get(
        "/test/admin",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403


def test_admin_route_accepts_admin(client: TestClient) -> None:
    client.post(
        "/api/auth/register",
        json={
            "email": "admin@example.com",
            "username": "administrator",
            "password": "securepass",
        },
    )
    with SessionLocal() as session:
        user = session.query(User).filter_by(username="administrator").first()
        user.role = UserRole.ADMIN
        session.commit()

    login = client.post(
        "/api/auth/login",
        json={"identifier": "administrator", "password": "securepass"},
    )
    token = login.json()["access_token"]
    response = client.get(
        "/test/admin",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
