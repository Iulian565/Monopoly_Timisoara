from pydantic import BaseModel, ConfigDict


class PropertyCatalogRead(BaseModel):
    id: int
    name: str
    color_group: str
    price: int
    base_rent: int
    upgrade_cost: int
    max_upgrades: int
    tile_position: int

    model_config = ConfigDict(from_attributes=True)


class OwnedPropertyRead(BaseModel):
    id: int
    game_id: int
    property_id: int
    owner_player_id: int
    level: int
    mortgaged: bool
    property: PropertyCatalogRead

    model_config = ConfigDict(from_attributes=True)


class RentRead(BaseModel):
    current_rent: int
