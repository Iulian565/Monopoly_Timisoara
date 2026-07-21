from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class PropertyCatalog(Base):
    __tablename__ = "property_catalog"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    color_group: Mapped[str] = mapped_column(String(40), index=True, nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    base_rent: Mapped[int] = mapped_column(Integer, nullable=False)
    upgrade_cost: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    max_upgrades: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    tile_position: Mapped[int] = mapped_column(Integer, unique=True, nullable=False)

    board_tile = relationship("BoardTile", back_populates="property_catalog", uselist=False)
    owned_instances = relationship("GameOwnedProperty", back_populates="property")
