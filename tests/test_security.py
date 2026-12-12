from datetime import timedelta

from app.modules.auth.security import JwtProvider, PasswordHasher


def test_password_hasher_round_trip() -> None:
    hasher = PasswordHasher()
    digest = hasher.hash("securepass")

    assert hasher.verify("securepass", digest)
    assert not hasher.verify("wrongpassword", digest)


def test_jwt_provider_round_trip() -> None:
    provider = JwtProvider("test-secret", "HS256")
    token = provider.create_access_token("42", 30)

    assert provider.decode_access_token(token)["sub"] == "42"


def test_jwt_provider_rejects_expired_token() -> None:
    provider = JwtProvider("test-secret", "HS256")
    token = provider.create_access_token("42", 30)

    expired = JwtProvider("test-secret", "HS256").create_access_token(
        "42",
        timedelta(minutes=-1),
    )

    assert token
    try:
        provider.decode_access_token(expired)
    except ValueError:
        return
    raise AssertionError("Expired token was accepted")
