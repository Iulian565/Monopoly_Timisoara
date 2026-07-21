from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.exceptions import BadRequestError, NotFoundError
from app.db.database import get_db
from app.models.user import User
from app.repositories.property_repository import PropertyRepository
from app.schemas.property_schema import OwnedPropertyRead, PropertyCatalogRead, RentRead
from app.services.game_service import GameService
from app.ws.connection_manager import manager


router = APIRouter(tags=["properties"])


def _notify(background_tasks: BackgroundTasks, game_id: int) -> None:
    background_tasks.add_task(manager.broadcast_json, game_id, {"type": "game_updated", "gameId": game_id})


@router.get("/properties", response_model=list[PropertyCatalogRead])
def list_properties(db: Annotated[Session, Depends(get_db)]):
    return PropertyRepository.list_catalog(db)


@router.get("/properties/{property_id}", response_model=PropertyCatalogRead)
def get_property(property_id: int, db: Annotated[Session, Depends(get_db)]):
    catalog_property = PropertyRepository.get_catalog_property(db, property_id)
    if not catalog_property:
        raise NotFoundError("Proprietatea nu exista.")
    return catalog_property


@router.get("/games/{game_id}/owned-properties", response_model=list[OwnedPropertyRead])
def list_game_owned_properties(game_id: int, db: Annotated[Session, Depends(get_db)]):
    GameService.get_game(db, game_id)
    return PropertyRepository.list_owned_by_game(db, game_id)


@router.post("/games/{game_id}/buy", response_model=OwnedPropertyRead)
def buy_current_property(
    game_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.buy_current_property(db, game_id, current_user)
    _notify(background_tasks, game_id)
    return result


@router.post("/games/{game_id}/buy-property", response_model=OwnedPropertyRead)
def buy_property_from_payload(
    game_id: int,
    data: dict,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    tile_position = data.get("tilePosition") or data.get("tile_position") or data.get("boardPosition")
    if tile_position is not None:
        catalog_property = PropertyRepository.get_catalog_property_by_tile_position(db, int(tile_position))
        if not catalog_property:
            raise NotFoundError("Nu exista proprietate cumparabila pe aceasta pozitie.")
        result = GameService.buy_property(db, game_id, catalog_property.id, current_user)
        _notify(background_tasks, game_id)
        return result

    property_id = data.get("propertyId") or data.get("property_id")
    if not property_id:
        result = GameService.buy_current_property(db, game_id, current_user)
    else:
        result = GameService.buy_property(db, game_id, int(property_id), current_user)
    _notify(background_tasks, game_id)
    return result


@router.post("/games/{game_id}/properties/{property_id}/buy", response_model=OwnedPropertyRead)
def buy_property(
    game_id: int,
    property_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.buy_property(db, game_id, property_id, current_user)
    _notify(background_tasks, game_id)
    return result


@router.post("/games/{game_id}/properties/{property_id}/purchase", response_model=OwnedPropertyRead)
def purchase_property_for_player(
    game_id: int,
    property_id: int,
    data: dict,
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    raw_player_id = data.get("playerId") or data.get("player_id") or data.get("ownerPlayerId") or data.get("owner_player_id")
    if raw_player_id is None:
        raise BadRequestError("Campul playerId este obligatoriu pentru cumpararea demo.")
    player_id = int(raw_player_id)
    result = GameService.purchase_property_for_player(db, game_id, property_id, player_id)
    _notify(background_tasks, game_id)
    return result


@router.post("/games/{game_id}/properties/{property_id}/transfer", response_model=OwnedPropertyRead)
def transfer_property(
    game_id: int,
    property_id: int,
    data: dict,
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    raw_from_player_id = data.get("fromPlayerId") or data.get("from_player_id")
    raw_to_player_id = data.get("toPlayerId") or data.get("to_player_id")
    if raw_from_player_id is None or raw_to_player_id is None:
        raise BadRequestError("Campurile fromPlayerId si toPlayerId sunt obligatorii pentru transfer.")
    result = GameService.transfer_property(
        db,
        game_id,
        property_id,
        int(raw_from_player_id),
        int(raw_to_player_id),
    )
    _notify(background_tasks, game_id)
    return result


@router.patch("/games/{game_id}/properties/{property_id}", response_model=OwnedPropertyRead)
def update_owned_property(
    game_id: int,
    property_id: int,
    data: dict,
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.update_owned_property(db, game_id, property_id, data)
    _notify(background_tasks, game_id)
    return result


@router.delete("/games/{game_id}/properties/{property_id}")
def release_property(game_id: int, property_id: int, background_tasks: BackgroundTasks, db: Annotated[Session, Depends(get_db)]):
    result = GameService.release_property(db, game_id, property_id)
    _notify(background_tasks, game_id)
    return result


@router.post("/games/{game_id}/properties/{property_id}/upgrade", response_model=OwnedPropertyRead)
def upgrade_property(
    game_id: int,
    property_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.build_upgrade(db, game_id, property_id, current_user)
    _notify(background_tasks, game_id)
    return result


@router.patch("/games/{game_id}/properties/{property_id}/build", response_model=OwnedPropertyRead)
def build_property(
    game_id: int,
    property_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.build_upgrade(db, game_id, property_id, current_user)
    _notify(background_tasks, game_id)
    return result


@router.post("/games/{game_id}/properties/{property_id}/mortgage", response_model=OwnedPropertyRead)
def mortgage_property(
    game_id: int,
    property_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.mortgage_property(db, game_id, property_id, current_user)
    _notify(background_tasks, game_id)
    return result


@router.post("/games/{game_id}/properties/{property_id}/pay-rent")
def pay_rent(
    game_id: int,
    property_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.pay_rent(db, game_id, property_id, current_user)
    _notify(background_tasks, game_id)
    return result


@router.get("/games/{game_id}/properties/{property_id}/rent", response_model=RentRead)
def get_rent(game_id: int, property_id: int, db: Annotated[Session, Depends(get_db)]):
    return RentRead(current_rent=GameService.calculate_rent(db, game_id, property_id))
