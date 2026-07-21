from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.refresh_token import RefreshToken


class TokenRepository:
    @staticmethod
    def create(db: Session, token: str, user_id: int, expires_at: datetime) -> RefreshToken:
        refresh_token = RefreshToken(token=token, user_id=user_id, expires_at=expires_at)
        db.add(refresh_token)
        return refresh_token

    @staticmethod
    def get_active(db: Session, token: str) -> Optional[RefreshToken]:
        return db.scalar(
            select(RefreshToken).where(
                RefreshToken.token == token,
                RefreshToken.revoked_at.is_(None),
                RefreshToken.expires_at > datetime.now(timezone.utc),
            )
        )

    @staticmethod
    def revoke(db: Session, token: str) -> None:
        refresh_token = db.scalar(select(RefreshToken).where(RefreshToken.token == token))
        if refresh_token:
            refresh_token.revoked_at = datetime.now(timezone.utc)
