from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import get_db
from app.repositories.player_repository import PlayerRepository
from app.services.game_service import GameService


router = APIRouter(prefix="/game-settings", tags=["game-settings"])


def _defaults() -> dict:
    return {
        "playerCount": settings.min_players,
        "minPlayers": settings.min_players,
        "maxPlayers": settings.max_players,
        "initialMoney": settings.start_money,
        "startBonus": settings.start_bonus,
        "maxRounds": settings.max_rounds,
        "withBots": True,
        "demoMode": False,
        "rules": {
            "doubleRollTile": "Canalul Bega",
            "jailTile": "Bastionul Theresia",
            "taxesEnabled": True,
            "eventsEnabled": True,
        },
    }


@router.get("/defaults")
def game_settings_defaults():
    return _defaults()


@router.get("/games/{game_id}")
def game_settings_for_game(game_id: int, db: Annotated[Session, Depends(get_db)]):
    game = GameService.get_game(db, game_id)
    players = PlayerRepository.list_by_game(db, game_id)
    defaults = _defaults()
    return {
        **defaults,
        "gameId": game.id,
        "status": game.status,
        "playerCount": len(players) or defaults["playerCount"],
        "initialMoney": players[0].money if players else defaults["initialMoney"],
        "maxRounds": game.max_rounds,
        "withBots": any(player.user_id is None for player in players),
    }
