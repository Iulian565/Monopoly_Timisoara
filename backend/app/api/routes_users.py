from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.db.database import get_db
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserRead


router = APIRouter(prefix="/users", tags=["users"])


@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: int, db: Annotated[Session, Depends(get_db)]):
    user = UserRepository.get_by_id(db, user_id)
    if not user:
        raise NotFoundError("Utilizatorul nu exista.")
    return user
