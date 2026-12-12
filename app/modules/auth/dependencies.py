from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.infrastructure.database import get_db
from app.modules.auth.models import User, UserRole
from app.modules.auth.repository import SqlAlchemyUserRepository
from app.modules.auth.security import JwtProvider, PasswordHasher
from app.modules.auth.service import AuthService


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    settings = get_settings()
    return AuthService(
        SqlAlchemyUserRepository(db),
        PasswordHasher(),
        JwtProvider(settings.jwt_secret_key, settings.jwt_algorithm),
        settings.jwt_access_token_expire_minutes,
    )


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    if authorization is None:
        raise HTTPException(status_code=401, detail="Invalid or missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="Invalid or missing token")

    settings = get_settings()
    provider = JwtProvider(settings.jwt_secret_key, settings.jwt_algorithm)
    try:
        claims = provider.decode_access_token(token)
        user_id = int(claims["sub"])
    except (ValueError, KeyError, TypeError):
        raise HTTPException(status_code=401, detail="Invalid or missing token")

    user = SqlAlchemyUserRepository(db).get_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid or missing token")
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required",
        )
    return user
