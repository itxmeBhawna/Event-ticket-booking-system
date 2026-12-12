from datetime import timedelta

import pytest

from app.modules.auth.security import JwtProvider, PasswordHasher


def test_password_hasher_round_trip() -> None:
    hasher = PasswordHasher()
    digest = hasher.hash("securepass")

    assert hasher.verify("securepass", digest)
    assert not hasher.verify("wrongpassword", digest)


def test_jwt_provider_round_trip() -> None:
    secret = "test-secret-with-at-least-32-bytes"
    provider = JwtProvider(secret, "HS256")
    token = provider.create_access_token("42", 30)

    assert provider.decode_access_token(token)["sub"] == "42"


def test_jwt_provider_rejects_expired_token() -> None:
    secret = "test-secret-with-at-least-32-bytes"
    provider = JwtProvider(secret, "HS256")
    expired = JwtProvider(secret, "HS256").create_access_token(
        "42",
        timedelta(minutes=-1),
    )

    with pytest.raises(ValueError):
        provider.decode_access_token(expired)
