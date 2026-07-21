from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class PlayerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    user_id: Optional[int] = None


class PlayerRead(BaseModel):
    id: int
    game_id: int
    user_id: Optional[int]
    name: str
    money: int
    position: int
    turn_order: int
    skipped_turns: int
    bankrupt: bool
    has_rolled: bool

    model_config = ConfigDict(from_attributes=True)


class PlayerStatusUpdate(BaseModel):
    bankrupt: bool
