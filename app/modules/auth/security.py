from datetime import timedelta

import jwt
from pwdlib import PasswordHash


class PasswordHasher:
    def __init__(self) -> None:
        self.password_hash = PasswordHash.recommended()

    def hash(self, password: str) -> str:
        return self.password_hash.hash(password)

    def verify(self, password: str, hashed_password: str) -> bool:
        return self.password_hash.verify(password, hashed_password)


class JwtProvider:
    def __init__(self, secret_key: str, algorithm: str) -> None:
        self.secret_key = secret_key
        self.algorithm = algorithm

    def create_access_token(
        self,
        subject: str,
        expires_minutes: int | timedelta = 30,
    ) -> str:
        from datetime import datetime, UTC

        if isinstance(expires_minutes, timedelta):
            expires = datetime.now(UTC) + expires_minutes
        else:
            expires = datetime.now(UTC) + timedelta(minutes=expires_minutes)
        return jwt.encode(
            {"sub": subject, "exp": expires, "iat": datetime.now(UTC)},
            self.secret_key,
            algorithm=self.algorithm,
        )

    def decode_access_token(self, token: str) -> dict:
        try:
            return jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm],
            )
        except jwt.PyJWTError as exc:
            raise ValueError("Invalid or expired token") from exc
