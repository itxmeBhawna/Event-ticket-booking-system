from fastapi.testclient import TestClient


def register(
    client: TestClient,
    email: str = "user@example.com",
    username: str = "testuser",
    password: str = "securepass",
    role: str = "user",
) -> object:
    return client.post(
        "/api/auth/register",
        json={
            "email": email,
            "username": username,
            "password": password,
            "role": role,
        },
    )


def login(client: TestClient, identifier: str, password: str) -> object:
    return client.post(
        "/api/auth/login",
        json={"identifier": identifier, "password": password},
    )


def test_register_success_assigns_user_role(client: TestClient) -> None:
    response = register(client, role="admin")

    assert response.status_code == 201
    assert response.json()["email"] == "user@example.com"
    assert response.json()["username"] == "testuser"
    assert response.json()["role"] == "user"


def test_register_rejects_duplicate_email(client: TestClient) -> None:
    register(client)

    response = register(client, username="other")

    assert response.status_code == 409


def test_register_rejects_duplicate_username(client: TestClient) -> None:
    register(client)

    response = register(client, email="other@example.com")

    assert response.status_code == 409


def test_register_rejects_short_password(client: TestClient) -> None:
    response = register(client, password="short")

    assert response.status_code == 422


def test_register_rejects_invalid_email(client: TestClient) -> None:
    response = register(client, email="not-an-email")

    assert response.status_code == 422


def test_login_success(client: TestClient) -> None:
    register(client)

    response = login(client, "user@example.com", "securepass")

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_current_user_requires_token_and_returns_role(
    client: TestClient,
    user_headers: dict[str, str],
) -> None:
    response = client.get("/api/auth/me", headers=user_headers)

    assert response.status_code == 200
    assert response.json()["username"] == "user"
    assert response.json()["role"] == "user"


def test_current_user_rejects_missing_token(client: TestClient) -> None:
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_login_rejects_unknown_user(client: TestClient) -> None:
    response = login(client, "missing@example.com", "securepass")

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}


def test_login_rejects_wrong_password(client: TestClient) -> None:
    register(client)

    response = login(client, "testuser", "wrongpassword")

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}
