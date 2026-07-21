from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.exceptions import UnauthorizedError
from app.core.security import decode_token
from app.db.database import get_db
from app.models.user import User
from app.repositories.user_repository import UserRepository


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: Annotated[Session, Depends(get_db)]) -> User:
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        raise UnauthorizedError("Token invalid sau expirat.")

    user = None
    user_id = payload.get("userId")
    if user_id is not None:
        try:
            user = UserRepository.get_by_id(db, int(user_id))
        except (TypeError, ValueError):
            raise UnauthorizedError("Token invalid.") from None

    if user is None:
        subject = payload.get("sub")
        if isinstance(subject, str) and subject.isdigit():
            user = UserRepository.get_by_id(db, int(subject))
        elif isinstance(subject, str):
            user = UserRepository.get_by_username(db, subject)

    if not user or not user.is_active:
        raise UnauthorizedError("Utilizator indisponibil.")
    return user
