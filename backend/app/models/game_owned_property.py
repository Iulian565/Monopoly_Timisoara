from sqlalchemy import Boolean, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class GameOwnedProperty(Base):
    __tablename__ = "game_owned_properties"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    game_id: Mapped[int] = mapped_column(ForeignKey("games.id", ondelete="CASCADE"), nullable=False, index=True)
    property_id: Mapped[int] = mapped_column(ForeignKey("property_catalog.id"), nullable=False, index=True)
    owner_player_id: Mapped[int] = mapped_column(ForeignKey("game_players.id"), nullable=False, index=True)
    level: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    mortgaged: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    game = relationship("Game", back_populates="owned_properties")
    property = relationship("PropertyCatalog", back_populates="owned_instances")
    owner = relationship("GamePlayer", back_populates="owned_properties")
