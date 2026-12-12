from typing import Protocol

from app.core.errors import DuplicateUserError, InvalidCredentialsError
from app.modules.auth.models import User, UserRole
from app.modules.auth.repository import UserRepositoryProtocol


class PasswordHasherProtocol(Protocol):
    def hash(self, password: str) -> str: ...
    def verify(self, password: str, hashed_password: str) -> bool: ...


class TokenProviderProtocol(Protocol):
    def create_access_token(
        self,
        subject: str,
        expires_minutes: int,
    ) -> str: ...


class AuthService:
    def __init__(
        self,
        repository: UserRepositoryProtocol,
        hasher: PasswordHasherProtocol,
        tokens: TokenProviderProtocol,
        access_token_expire_minutes: int,
    ) -> None:
        self.repository = repository
        self.hasher = hasher
        self.tokens = tokens
        self.access_token_expire_minutes = access_token_expire_minutes

    def register(
        self,
        email: str,
        username: str,
        password: str,
    ) -> User:
        normalized_email = email.strip().lower()
        normalized_username = username.strip().lower()
        if (
            self.repository.find_by_email(normalized_email)
            or self.repository.find_by_username(normalized_username)
        ):
            raise DuplicateUserError("Email or username already exists")

        user = User(
            email=normalized_email,
            username=normalized_username,
            hashed_password=self.hasher.hash(password),
            role=UserRole.USER,
        )
        return self.repository.add(user)

    def login(self, identifier: str, password: str) -> str:
        user = self.repository.find_by_email_or_username(identifier)
        if (
            user is None
            or not self.hasher.verify(password, user.hashed_password)
        ):
            raise InvalidCredentialsError("Invalid credentials")
        return self.tokens.create_access_token(
            str(user.id),
            self.access_token_expire_minutes,
        )
