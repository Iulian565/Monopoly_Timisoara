from typing import Optional

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.user import User
from app.schemas.user_schema import UserCreate


class UserRepository:
    @staticmethod
    def get_by_id(db: Session, user_id: int) -> Optional[User]:
        return db.get(User, user_id)

    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[User]:
        return db.scalar(select(User).where(User.email == email))

    @staticmethod
    def get_by_username(db: Session, username: str) -> Optional[User]:
        return db.scalar(select(User).where(User.username == username))

    @staticmethod
    def get_by_email_or_username(db: Session, email: str, username: str) -> Optional[User]:
        return db.scalar(select(User).where(or_(User.email == email, User.username == username)))

    @staticmethod
    def create(db: Session, data: UserCreate) -> User:
        user = User(username=data.username, email=str(data.email), hashed_password=hash_password(data.password))
        db.add(user)
        return user
