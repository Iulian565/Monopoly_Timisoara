from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import get_db
from app.repositories.board_repository import BoardRepository
from app.schemas.board_schema import BoardConfigRead, BoardTileRead


router = APIRouter(prefix="/board", tags=["board"])


@router.get("", response_model=BoardConfigRead)
def get_board_config(db: Annotated[Session, Depends(get_db)]):
    return BoardConfigRead(
        start_money=settings.start_money,
        start_bonus=settings.start_bonus,
        min_players=settings.min_players,
        max_players=settings.max_players,
        max_rounds=settings.max_rounds,
        tiles_count=BoardRepository.count_tiles(db),
    )


@router.get("/tiles", response_model=list[BoardTileRead])
def get_board_tiles(db: Annotated[Session, Depends(get_db)]):
    return BoardRepository.list_tiles(db)
