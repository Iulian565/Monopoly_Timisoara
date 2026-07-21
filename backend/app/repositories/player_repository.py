from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.game_player import GamePlayer


class PlayerRepository:
    @staticmethod
    def list_by_game(db: Session, game_id: int, include_bankrupt: bool = True) -> list[GamePlayer]:
        query = select(GamePlayer).where(GamePlayer.game_id == game_id).order_by(GamePlayer.turn_order)
        if not include_bankrupt:
            query = query.where(GamePlayer.bankrupt.is_(False))
        return list(db.scalars(query).all())

    @staticmethod
    def get(db: Session, player_id: int) -> Optional[GamePlayer]:
        return db.get(GamePlayer, player_id)

    @staticmethod
    def add_to_game(db: Session, game_id: int, name: str, turn_order: int, user_id: Optional[int] = None) -> GamePlayer:
        player = GamePlayer(game_id=game_id, user_id=user_id, name=name, turn_order=turn_order)
        db.add(player)
        return player
