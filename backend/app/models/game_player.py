from typing import Optional

from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.config import settings
from app.db.database import Base


class GamePlayer(Base):
    __tablename__ = "game_players"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    game_id: Mapped[int] = mapped_column(ForeignKey("games.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    money: Mapped[int] = mapped_column(Integer, default=settings.start_money, nullable=False)
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    turn_order: Mapped[int] = mapped_column(Integer, nullable=False)
    skipped_turns: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    bankrupt: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    has_rolled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    game = relationship("Game", back_populates="players", foreign_keys=[game_id])
    user = relationship("User", back_populates="players")
    owned_properties = relationship("GameOwnedProperty", back_populates="owner")
    moves = relationship("HistoryMove", back_populates="player")
