from typing import Protocol

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.modules.auth.models import User


class UserRepositoryProtocol(Protocol):
    def find_by_email_or_username(self, identifier: str) -> User | None: ...
    def find_by_email(self, email: str) -> User | None: ...
    def find_by_username(self, username: str) -> User | None: ...
    def add(self, user: User) -> User: ...
    def get_by_id(self, user_id: int) -> User | None: ...


class SqlAlchemyUserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def find_by_email_or_username(self, identifier: str) -> User | None:
        normalized = identifier.strip().lower()
        return self.db.query(User).filter(
            or_(User.email == normalized, User.username == normalized)
        ).first()

    def find_by_email(self, email: str) -> User | None:
        return self.db.query(User).filter(
            User.email == email.strip().lower()
        ).first()

    def find_by_username(self, username: str) -> User | None:
        return self.db.query(User).filter(
            User.username == username.strip().lower()
        ).first()

    def add(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)
