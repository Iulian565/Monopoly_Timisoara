from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.schemas.property_schema import PropertyCatalogRead


class BoardTileRead(BaseModel):
    id: int
    position: int
    name: str
    tile_type: str
    property_catalog_id: Optional[int]
    amount: int
    effect: Optional[str]
    property_catalog: Optional[PropertyCatalogRead]

    model_config = ConfigDict(from_attributes=True)


class BoardConfigRead(BaseModel):
    start_money: int
    start_bonus: int
    min_players: int
    max_players: int
    max_rounds: int
    tiles_count: int
