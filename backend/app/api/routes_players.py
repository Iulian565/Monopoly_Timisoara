from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.db.database import get_db
from app.repositories.player_repository import PlayerRepository
from app.repositories.property_repository import PropertyRepository
from app.schemas.player_schema import PlayerCreate, PlayerRead, PlayerStatusUpdate
from app.schemas.property_schema import OwnedPropertyRead
from app.services.game_service import GameService
from app.ws.connection_manager import manager


router = APIRouter(prefix="/games/{game_id}/players", tags=["players"])


def _notify(background_tasks: BackgroundTasks, game_id: int) -> None:
    background_tasks.add_task(manager.broadcast_json, game_id, {"type": "game_updated", "gameId": game_id})


@router.post("", response_model=PlayerRead)
def add_player(game_id: int, data: PlayerCreate, background_tasks: BackgroundTasks, db: Annotated[Session, Depends(get_db)]):
    player = GameService.add_player(db, game_id, data)
    _notify(background_tasks, game_id)
    return player


@router.get("", response_model=list[PlayerRead])
def list_players(game_id: int, db: Annotated[Session, Depends(get_db)]):
    GameService.get_game(db, game_id)
    return PlayerRepository.list_by_game(db, game_id)


@router.get("/{player_id}", response_model=PlayerRead)
def get_player(game_id: int, player_id: int, db: Annotated[Session, Depends(get_db)]):
    GameService.get_game(db, game_id)
    player = PlayerRepository.get(db, player_id)
    if not player or player.game_id != game_id:
        raise NotFoundError("Jucatorul nu exista in acest joc.")
    return player


@router.get("/{player_id}/properties", response_model=list[OwnedPropertyRead])
def get_player_properties(game_id: int, player_id: int, db: Annotated[Session, Depends(get_db)]):
    GameService.get_game(db, game_id)
    player = PlayerRepository.get(db, player_id)
    if not player or player.game_id != game_id:
        raise NotFoundError("Jucatorul nu exista in acest joc.")
    return PropertyRepository.list_owned_by_player(db, player_id)


@router.get("/{player_id}/balance")
def get_player_balance(game_id: int, player_id: int, db: Annotated[Session, Depends(get_db)]):
    GameService.get_game(db, game_id)
    player = PlayerRepository.get(db, player_id)
    if not player or player.game_id != game_id:
        raise NotFoundError("Jucatorul nu exista in acest joc.")
    return {"balance": player.money}


@router.patch("/{player_id}/status", response_model=PlayerRead)
def update_player_status(
    game_id: int,
    player_id: int,
    data: PlayerStatusUpdate,
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    GameService.get_game(db, game_id)
    player = PlayerRepository.get(db, player_id)
    if not player or player.game_id != game_id:
        raise NotFoundError("Jucatorul nu exista in acest joc.")
    player.bankrupt = data.bankrupt
    db.commit()
    db.refresh(player)
    _notify(background_tasks, game_id)
    return player


@router.patch("/{player_id}", response_model=PlayerRead)
def update_player(
    game_id: int,
    player_id: int,
    data: dict,
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    player = GameService.update_player(db, game_id, player_id, data)
    _notify(background_tasks, game_id)
    return player


@router.delete("/{player_id}")
def delete_player(game_id: int, player_id: int, background_tasks: BackgroundTasks, db: Annotated[Session, Depends(get_db)]):
    result = GameService.remove_player(db, game_id, player_id)
    _notify(background_tasks, game_id)
    return result
