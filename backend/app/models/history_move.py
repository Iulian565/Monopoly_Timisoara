from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class HistoryMove(Base):
    __tablename__ = "history_moves"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    game_id: Mapped[int] = mapped_column(ForeignKey("games.id", ondelete="CASCADE"), nullable=False, index=True)
    player_id: Mapped[int] = mapped_column(ForeignKey("game_players.id"), nullable=False, index=True)
    from_position: Mapped[int] = mapped_column(Integer, nullable=False)
    to_position: Mapped[int] = mapped_column(Integer, nullable=False)
    dice_one: Mapped[int] = mapped_column(Integer, nullable=False)
    dice_two: Mapped[int] = mapped_column(Integer, nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    game = relationship("Game", back_populates="moves")
    player = relationship("GamePlayer", back_populates="moves")
