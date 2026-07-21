from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import create_access_token, create_refresh_token, decode_token, verify_password
from app.repositories.token_repository import TokenRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth_schema import LoginRequest, RegisterRequest, TokenPair
from app.schemas.user_schema import UserCreate


class AuthService:
    @staticmethod
    def register(db: Session, data: RegisterRequest):
        existing_user = UserRepository.get_by_email_or_username(db, str(data.email), data.username)
        if existing_user:
            raise ConflictError("Username sau email deja folosit.")

        user = UserRepository.create(db, UserCreate(**data.model_dump()))
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def login(db: Session, data: LoginRequest) -> TokenPair:
        user = UserRepository.get_by_username(db, data.username)
        if not user:
            raise UnauthorizedError("Username sau parola incorecta.")
        if not verify_password(data.password, user.hashed_password):
            raise UnauthorizedError("Username sau parola incorecta.")

        token_pair = AuthService._issue_tokens(db, user)
        db.commit()
        return token_pair

    @staticmethod
    def refresh(db: Session, refresh_token: Optional[str]) -> TokenPair:
        if not refresh_token:
            raise UnauthorizedError("Refresh token lipsa.")

        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise UnauthorizedError("Refresh token invalid.")

        stored_token = TokenRepository.get_active(db, refresh_token)
        if not stored_token:
            raise UnauthorizedError("Refresh token expirat sau revocat.")

        user = UserRepository.get_by_id(db, stored_token.user_id)
        if not user or not user.is_active:
            raise UnauthorizedError("Utilizator indisponibil.")

        TokenRepository.revoke(db, refresh_token)
        token_pair = AuthService._issue_tokens(db, user)
        db.commit()
        return token_pair

    @staticmethod
    def logout(db: Session, refresh_token: Optional[str] = None) -> None:
        if refresh_token:
            TokenRepository.revoke(db, refresh_token)
        db.commit()

    @staticmethod
    def _issue_tokens(db: Session, user) -> TokenPair:
        claims = {
            "userId": user.id,
            "username": user.username,
            "email": user.email,
            "role": "USER",
        }
        access_token = create_access_token(user.username, claims)
        refresh_token = create_refresh_token(user.username, claims)
        expires_at = datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)
        TokenRepository.create(db, refresh_token, user.id, expires_at)
        return TokenPair(access_token=access_token, refresh_token=refresh_token, username=user.username, user_id=user.id)
