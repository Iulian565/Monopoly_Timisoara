from typing import Optional

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class BoardTile(Base):
    __tablename__ = "board_tiles"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    position: Mapped[int] = mapped_column(Integer, unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    tile_type: Mapped[str] = mapped_column(String(40), nullable=False)
    property_catalog_id: Mapped[Optional[int]] = mapped_column(ForeignKey("property_catalog.id"), nullable=True)
    amount: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    effect: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)

    property_catalog = relationship("PropertyCatalog", back_populates="board_tile")
