from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.board_tile import BoardTile


class BoardRepository:
    @staticmethod
    def list_tiles(db: Session) -> list[BoardTile]:
        return list(
            db.scalars(
                select(BoardTile).options(selectinload(BoardTile.property_catalog)).order_by(BoardTile.position)
            ).all()
        )

    @staticmethod
    def get_tile_by_position(db: Session, position: int) -> Optional[BoardTile]:
        return db.scalar(
            select(BoardTile).where(BoardTile.position == position).options(selectinload(BoardTile.property_catalog))
        )

    @staticmethod
    def count_tiles(db: Session) -> int:
        return int(db.scalar(select(func.count(BoardTile.id))) or 0)
