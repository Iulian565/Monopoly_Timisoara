from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.schemas.game_schema import HistoryMoveRead
from app.services.event_service import EventService
from app.services.game_service import GameService
from app.ws.connection_manager import manager


router = APIRouter(tags=["cards"])


def _notify(background_tasks: BackgroundTasks, game_id: int) -> None:
    background_tasks.add_task(manager.broadcast_json, game_id, {"type": "game_updated", "gameId": game_id})


@router.get("/cards/chance")
def chance_cards():
    return EventService.list_local_events()


@router.get("/cards/community")
def community_cards():
    return EventService.list_community_events()


@router.post("/games/{game_id}/cards/draw")
def draw_card(
    game_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.draw_card(db, game_id, current_user)
    _notify(background_tasks, game_id)
    return result


@router.post("/games/{game_id}/cards/{card_id}/apply")
def apply_card(
    game_id: int,
    card_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.apply_card(db, game_id, card_id, current_user)
    _notify(background_tasks, game_id)
    return result


@router.get("/games/{game_id}/cards/history", response_model=list[HistoryMoveRead])
def cards_history(game_id: int, db: Annotated[Session, Depends(get_db)]):
    return GameService.history(db, game_id)
