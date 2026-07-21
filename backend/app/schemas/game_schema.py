from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.player_schema import PlayerRead
from app.schemas.property_schema import OwnedPropertyRead


class GameCreate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=120)


class GameRead(BaseModel):
    id: int
    name: Optional[str]
    status: str
    round: int
    max_rounds: int
    current_player_id: Optional[int]
    winner_player_id: Optional[int]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class GameStateRead(GameRead):
    players: list[PlayerRead]
    owned_properties: list[OwnedPropertyRead]

    model_config = ConfigDict(from_attributes=True)


class DiceRollRead(BaseModel):
    dice_one: int
    dice_two: int
    total: int
    old_position: int
    new_position: int
    tile_name: Optional[str]
    message: str


class LeaderboardEntryRead(BaseModel):
    player_id: int
    name: str
    money: int
    properties_value: int
    total_value: int
    bankrupt: bool


class HistoryMoveRead(BaseModel):
    id: int
    game_id: int
    player_id: int
    from_position: int
    to_position: int
    dice_one: int
    dice_two: int
    description: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
