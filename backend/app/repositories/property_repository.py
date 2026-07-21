from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.game_owned_property import GameOwnedProperty
from app.models.property_catalog import PropertyCatalog


class PropertyRepository:
    @staticmethod
    def list_catalog(db: Session) -> list[PropertyCatalog]:
        return list(db.scalars(select(PropertyCatalog).order_by(PropertyCatalog.tile_position)).all())

    @staticmethod
    def get_catalog_property(db: Session, property_id: int) -> Optional[PropertyCatalog]:
        return db.get(PropertyCatalog, property_id)

    @staticmethod
    def get_catalog_property_by_tile_position(db: Session, tile_position: int) -> Optional[PropertyCatalog]:
        return db.scalar(select(PropertyCatalog).where(PropertyCatalog.tile_position == tile_position))

    @staticmethod
    def list_by_color_group(db: Session, color_group: str) -> list[PropertyCatalog]:
        return list(db.scalars(select(PropertyCatalog).where(PropertyCatalog.color_group == color_group)).all())

    @staticmethod
    def get_owned(db: Session, game_id: int, property_id: int) -> Optional[GameOwnedProperty]:
        return db.scalar(
            select(GameOwnedProperty)
            .where(GameOwnedProperty.game_id == game_id, GameOwnedProperty.property_id == property_id)
            .options(selectinload(GameOwnedProperty.property))
        )

    @staticmethod
    def list_owned_by_game(db: Session, game_id: int) -> list[GameOwnedProperty]:
        return list(
            db.scalars(
                select(GameOwnedProperty)
                .where(GameOwnedProperty.game_id == game_id)
                .options(selectinload(GameOwnedProperty.property))
            ).all()
        )

    @staticmethod
    def list_owned_by_player(db: Session, player_id: int) -> list[GameOwnedProperty]:
        return list(
            db.scalars(
                select(GameOwnedProperty)
                .where(GameOwnedProperty.owner_player_id == player_id)
                .options(selectinload(GameOwnedProperty.property))
            ).all()
        )

    @staticmethod
    def create_owned(db: Session, game_id: int, property_id: int, owner_player_id: int) -> GameOwnedProperty:
        owned = GameOwnedProperty(game_id=game_id, property_id=property_id, owner_player_id=owner_player_id)
        db.add(owned)
        return owned

    @staticmethod
    def delete_owned(db: Session, owned: GameOwnedProperty) -> None:
        db.delete(owned)
