from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Body, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.schemas.game_schema import DiceRollRead, GameCreate, GameRead, HistoryMoveRead, LeaderboardEntryRead
from app.services.game_service import GameService
from app.ws.connection_manager import manager


router = APIRouter(prefix="/games", tags=["games"])


def _notify(background_tasks: BackgroundTasks, game_id: int, event: str = "game_updated") -> None:
    background_tasks.add_task(manager.broadcast_json, game_id, {"type": event, "gameId": game_id})


@router.get("", response_model=list[GameRead])
def list_games(db: Annotated[Session, Depends(get_db)]):
    return GameService.list_games(db)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_game(
    data: dict,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    if data.get("ownerPlayer"):
        return GameService.create_lobby_for_user(db, data, current_user)
    return GameService.create_game(db, GameCreate(name=data.get("name")))


@router.get("/my-games")
def my_games(current_user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]):
    return GameService.list_frontend_games(db, current_user)


@router.post("/create", status_code=status.HTTP_201_CREATED)
def create_frontend_game(
    data: dict,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return GameService.create_frontend_game(db, data, current_user)


@router.post("/demo/reset", status_code=status.HTTP_201_CREATED)
def reset_demo_game(db: Annotated[Session, Depends(get_db)], data: dict | None = Body(default=None)):
    return GameService.create_demo_game(db, data or {})


@router.get("/demo/data")
def demo_data(db: Annotated[Session, Depends(get_db)]):
    return GameService.create_demo_game(db, {})


@router.get("/{game_id}", response_model=GameRead)
def get_game(game_id: int, db: Annotated[Session, Depends(get_db)]):
    return GameService.get_game(db, game_id)


@router.get("/{game_id}/state")
def get_game_state(game_id: int, db: Annotated[Session, Depends(get_db)]):
    return GameService.frontend_state(db, game_id)


@router.delete("/{game_id}")
def delete_game(game_id: int, background_tasks: BackgroundTasks, db: Annotated[Session, Depends(get_db)]):
    GameService.delete_game(db, game_id)
    _notify(background_tasks, game_id, "game_deleted")
    return {"message": "Jocul a fost sters cu succes."}


@router.patch("/{game_id}")
def update_game(game_id: int, data: dict, background_tasks: BackgroundTasks, db: Annotated[Session, Depends(get_db)]):
    game = GameService.get_game(db, game_id)
    if "name" in data:
        game.name = data["name"]
    if "maxRounds" in data:
        game.max_rounds = int(data["maxRounds"])
    db.commit()
    db.refresh(game)
    _notify(background_tasks, game_id)
    return game


@router.post("/{game_id}/join")
def join_game(
    game_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.join_game(db, game_id, current_user)
    _notify(background_tasks, game_id)
    return result


@router.post("/join-by-code")
def join_game_by_code(
    data: dict,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.join_game_by_code(db, str(data.get("code", "")), current_user)
    _notify(background_tasks, int(result["gameId"]))
    return result


@router.post("/{game_id}/leave")
def leave_game(
    game_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.leave_game(db, game_id, current_user)
    _notify(background_tasks, game_id)
    return result


@router.get("/{game_id}/settings")
def get_game_settings(game_id: int, db: Annotated[Session, Depends(get_db)]):
    game = GameService.get_game(db, game_id)
    players = GameService.frontend_state(db, game_id)["players"]
    return {
        "gameId": game.id,
        "status": game.status,
        "playerCount": len(players),
        "initialMoney": players[0]["money"] if players else None,
        "maxRounds": game.max_rounds,
    }


@router.patch("/{game_id}/settings")
def update_game_settings(game_id: int, data: dict, background_tasks: BackgroundTasks, db: Annotated[Session, Depends(get_db)]):
    result = GameService.update_settings(db, game_id, data)
    _notify(background_tasks, game_id)
    return result


@router.post("/{game_id}/start", response_model=GameRead)
def start_game(
    game_id: int,
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
    data: dict | None = Body(default=None),
):
    game = GameService.start_game(db, game_id, data)
    _notify(background_tasks, game_id)
    return game


@router.post("/{game_id}/roll-dice", response_model=DiceRollRead)
def roll_dice(
    game_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.roll_dice(db, game_id, current_user)
    _notify(background_tasks, game_id)
    return result


@router.post("/{game_id}/roll", response_model=DiceRollRead)
def roll(
    game_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.roll_dice(db, game_id, current_user)
    _notify(background_tasks, game_id)
    return result


@router.post("/{game_id}/end-turn", response_model=GameRead)
def end_turn(
    game_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    game = GameService.end_turn(db, game_id, current_user)
    _notify(background_tasks, game_id)
    return game


@router.get("/{game_id}/turn")
def current_turn(game_id: int, db: Annotated[Session, Depends(get_db)]):
    return GameService.current_turn(db, game_id)


@router.post("/{game_id}/move", response_model=DiceRollRead)
def move(
    game_id: int,
    data: dict,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.move_current_player(db, game_id, data, current_user)
    _notify(background_tasks, game_id)
    return result


@router.get("/{game_id}/leaderboard", response_model=list[LeaderboardEntryRead])
def leaderboard(game_id: int, db: Annotated[Session, Depends(get_db)]):
    return GameService.leaderboard(db, game_id)


@router.get("/{game_id}/moves/history", response_model=list[HistoryMoveRead])
def move_history(game_id: int, db: Annotated[Session, Depends(get_db)]):
    return GameService.history(db, game_id)


@router.post("/{game_id}/payments/transfer")
def transfer_payment(
    game_id: int,
    data: dict,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.payment_transfer(db, game_id, data, current_user)
    _notify(background_tasks, game_id)
    return result


@router.post("/{game_id}/payments/bank")
def bank_payment(
    game_id: int,
    data: dict,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.payment_bank(db, game_id, data, current_user)
    _notify(background_tasks, game_id)
    return result


@router.post("/{game_id}/payments/reward")
def reward_payment(
    game_id: int,
    data: dict,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    result = GameService.payment_reward(db, game_id, data, current_user)
    _notify(background_tasks, game_id)
    return result


@router.get("/{game_id}/payments/history", response_model=list[HistoryMoveRead])
def payment_history(game_id: int, db: Annotated[Session, Depends(get_db)]):
    return GameService.history(db, game_id)


@router.patch("/{game_id}/state")
def update_game_state(game_id: int, data: dict, background_tasks: BackgroundTasks, db: Annotated[Session, Depends(get_db)]):
    game = GameService.get_game(db, game_id)
    if "status" in data:
        game.status = str(data["status"]).lower()
    if "round" in data:
        game.round = int(data["round"])
    if "maxRounds" in data or "max_rounds" in data:
        game.max_rounds = int(data.get("maxRounds") or data.get("max_rounds"))
    if "currentPlayerId" in data or "current_player_id" in data:
        game.current_player_id = int(data.get("currentPlayerId") or data.get("current_player_id"))
    db.commit()
    db.refresh(game)
    _notify(background_tasks, game_id)
    return game


@router.post("/{game_id}/jail/send")
def jail_send(game_id: int, background_tasks: BackgroundTasks, db: Annotated[Session, Depends(get_db)]):
    result = GameService.jail_send(db, game_id)
    _notify(background_tasks, game_id)
    return result


@router.post("/{game_id}/jail/pay")
def jail_pay(
    game_id: int,
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
    data: dict | None = Body(default=None),
):
    result = GameService.jail_pay(db, game_id, int((data or {}).get("amount", 50)))
    _notify(background_tasks, game_id)
    return result


@router.post("/{game_id}/jail/roll")
def jail_roll(game_id: int, background_tasks: BackgroundTasks, db: Annotated[Session, Depends(get_db)]):
    result = GameService.jail_roll(db, game_id)
    _notify(background_tasks, game_id)
    return result


@router.post("/{game_id}/trades", status_code=status.HTTP_201_CREATED)
def create_trade(game_id: int, data: dict, background_tasks: BackgroundTasks, db: Annotated[Session, Depends(get_db)]):
    result = GameService.create_trade(db, game_id, data)
    _notify(background_tasks, game_id)
    return result


@router.post("/{game_id}/trades/{trade_id}/accept")
def accept_trade(game_id: int, trade_id: str, background_tasks: BackgroundTasks, db: Annotated[Session, Depends(get_db)]):
    result = GameService.accept_trade(db, game_id, trade_id)
    _notify(background_tasks, game_id)
    return result


@router.delete("/{game_id}/trades/{trade_id}")
def delete_trade(game_id: int, trade_id: str, background_tasks: BackgroundTasks, db: Annotated[Session, Depends(get_db)]):
    result = GameService.delete_trade(db, game_id, trade_id)
    _notify(background_tasks, game_id)
    return result
