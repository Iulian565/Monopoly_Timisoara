from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.game import Game


class GameRepository:
    @staticmethod
    def list(db: Session) -> list[Game]:
        return list(db.scalars(select(Game).order_by(Game.created_at.desc())).all())

    @staticmethod
    def get(db: Session, game_id: int) -> Optional[Game]:
        return db.scalar(
            select(Game)
            .where(Game.id == game_id)
            .options(selectinload(Game.players), selectinload(Game.owned_properties))
        )

    @staticmethod
    def create(db: Session, name: Optional[str] = None) -> Game:
        game = Game(name=name)
        db.add(game)
        return game

    @staticmethod
    def delete(db: Session, game: Game) -> None:
        db.delete(game)
