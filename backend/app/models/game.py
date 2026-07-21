from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.config import settings
from app.db.database import Base


class Game(Base):
    __tablename__ = "games"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="waiting", index=True, nullable=False)
    round: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    max_rounds: Mapped[int] = mapped_column(Integer, default=settings.max_rounds, nullable=False)
    current_player_id: Mapped[Optional[int]] = mapped_column(ForeignKey("game_players.id"), nullable=True)
    winner_player_id: Mapped[Optional[int]] = mapped_column(ForeignKey("game_players.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    players = relationship(
        "GamePlayer",
        back_populates="game",
        cascade="all, delete-orphan",
        foreign_keys="GamePlayer.game_id",
        order_by="GamePlayer.turn_order",
    )
    current_player = relationship("GamePlayer", foreign_keys=[current_player_id], post_update=True)
    winner = relationship("GamePlayer", foreign_keys=[winner_player_id], post_update=True)
    owned_properties = relationship("GameOwnedProperty", back_populates="game", cascade="all, delete-orphan")
    moves = relationship("HistoryMove", back_populates="game", cascade="all, delete-orphan")
