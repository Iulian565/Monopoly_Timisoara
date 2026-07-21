from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import BadRequestError, ConflictError, NotFoundError
from app.models.game import Game
from app.models.game_owned_property import GameOwnedProperty
from app.models.game_player import GamePlayer
from app.models.history_move import HistoryMove
from app.models.user import User
from app.repositories.board_repository import BoardRepository
from app.repositories.game_repository import GameRepository
from app.repositories.player_repository import PlayerRepository
from app.repositories.property_repository import PropertyRepository
from app.schemas.game_schema import DiceRollRead, GameCreate, LeaderboardEntryRead
from app.schemas.player_schema import PlayerCreate
from app.services.dice_service import DiceService
from app.services.event_service import EventService, LOCAL_EVENTS
from app.services.payment_service import PaymentService


PLAYER_COLORS = ["#ef4444", "#2563eb", "#16a34a", "#eab308", "#9333ea", "#db2777"]


def _coerce_bool(value, default: bool = False) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "da", "on"}
    return bool(value)


def _validated_settings(data: dict | None) -> dict:
    data = data or {}
    player_count = int(data.get("playerCount") or data.get("player_count") or settings.min_players)
    if not settings.min_players <= player_count <= settings.max_players:
        raise BadRequestError(f"Numarul de jucatori trebuie sa fie intre {settings.min_players} si {settings.max_players}.")
    initial_money = int(data.get("initialMoney") or data.get("initial_money") or settings.start_money)
    if initial_money <= 0:
        raise BadRequestError("Banii initiali trebuie sa fie un numar pozitiv.")
    max_rounds = int(data.get("maxRounds") or data.get("max_rounds") or settings.max_rounds)
    if max_rounds <= 0:
        raise BadRequestError("Numarul maxim de runde trebuie sa fie pozitiv.")
    return {
        "player_count": player_count,
        "initial_money": initial_money,
        "max_rounds": max_rounds,
        "with_bots": _coerce_bool(data.get("withBots", data.get("with_bots")), True),
    }


class GameService:
    @staticmethod
    def game_code(game_id: int) -> str:
        return f"TM-{game_id:04d}"

    @staticmethod
    def game_id_from_code(code: str) -> int:
        clean_code = code.strip().upper().replace(" ", "")
        if clean_code.startswith("TM-"):
            clean_code = clean_code[3:]
        if clean_code.startswith("TM"):
            clean_code = clean_code[2:]
        if not clean_code.isdigit():
            raise NotFoundError("Codul jocului nu este valid.")
        return int(clean_code)

    @staticmethod
    def list_games(db: Session) -> list[Game]:
        return GameRepository.list(db)

    @staticmethod
    def get_game(db: Session, game_id: int) -> Game:
        game = GameRepository.get(db, game_id)
        if not game:
            raise NotFoundError("Jocul nu exista.")
        return game

    @staticmethod
    def create_game(db: Session, data: GameCreate) -> Game:
        game = GameRepository.create(db, data.name)
        db.commit()
        db.refresh(game)
        return game

    @staticmethod
    def create_frontend_game(db: Session, data: dict, user: User) -> dict:
        game_settings = _validated_settings(data)
        name = data.get("name") or data.get("theme") or "Monopoly Timisoara"
        game = GameRepository.create(db, name)
        game.max_rounds = game_settings["max_rounds"]
        db.flush()
        first_player = PlayerRepository.add_to_game(db, game.id, user.username, 0, user.id)
        first_player.money = game_settings["initial_money"]
        with_bots = game_settings["with_bots"]
        if with_bots:
            for index in range(1, game_settings["player_count"]):
                bot = PlayerRepository.add_to_game(db, game.id, f"Bot {index}", index, None)
                bot.money = game_settings["initial_money"]
        db.flush()
        if with_bots:
            game.status = "active"
            game.round = 1
            game.current_player_id = first_player.id
        db.commit()
        db.refresh(game)
        return GameService.frontend_game_summary(db, game)

    @staticmethod
    def create_lobby_for_user(db: Session, data: dict, user: User) -> dict:
        game_settings = _validated_settings(data)
        game = GameRepository.create(db, data.get("name") or "Lobby Timisoara")
        game.max_rounds = game_settings["max_rounds"]
        db.flush()
        owner = PlayerRepository.add_to_game(db, game.id, user.username, 0, user.id)
        owner.money = game_settings["initial_money"]
        bot_count = int(data.get("botCount") or 0)
        for index in range(max(0, min(bot_count, settings.max_players - 1))):
            bot = PlayerRepository.add_to_game(db, game.id, f"Bot {index + 1}", index + 1, None)
            bot.money = game_settings["initial_money"]
        db.commit()
        db.refresh(game)
        return GameService.frontend_game_summary(db, game)

    @staticmethod
    def list_frontend_games(db: Session, user: User) -> list[dict]:
        games = GameRepository.list(db)
        summaries: list[dict] = []
        for game in games:
            players = PlayerRepository.list_by_game(db, game.id)
            if any(player.user_id == user.id for player in players) or game.status == "waiting":
                summaries.append(GameService.frontend_game_summary(db, game, players))
        return summaries

    @staticmethod
    def delete_game(db: Session, game_id: int) -> None:
        game = GameService.get_game(db, game_id)
        GameRepository.delete(db, game)
        db.commit()

    @staticmethod
    def add_player(db: Session, game_id: int, data: PlayerCreate) -> GamePlayer:
        game = GameService.get_game(db, game_id)
        if game.status != "waiting":
            raise ConflictError("Jucatorii pot fi adaugati doar in lobby.")

        players = PlayerRepository.list_by_game(db, game_id)
        if len(players) >= settings.max_players:
            raise ConflictError("Jocul este plin.")
        if any(player.name == data.name for player in players):
            raise ConflictError("Exista deja un jucator cu acest nume in joc.")

        player = PlayerRepository.add_to_game(db, game_id, data.name, len(players), data.user_id)
        if players:
            player.money = players[0].money
        db.commit()
        db.refresh(player)
        return player

    @staticmethod
    def join_game(db: Session, game_id: int, user: User) -> dict:
        game = GameService.get_game(db, game_id)
        if game.status != "waiting":
            raise ConflictError("Jocul este deja pornit.")
        players = PlayerRepository.list_by_game(db, game_id)
        if len(players) >= settings.max_players:
            raise ConflictError("Jocul este plin.")
        existing = next((player for player in players if player.user_id == user.id), None)
        if not existing:
            player = PlayerRepository.add_to_game(db, game_id, user.username, len(players), user.id)
            if players:
                player.money = players[0].money
        db.commit()
        db.refresh(game)
        return GameService.frontend_game_summary(db, game)

    @staticmethod
    def join_game_by_code(db: Session, code: str, user: User) -> dict:
        return GameService.join_game(db, GameService.game_id_from_code(code), user)

    @staticmethod
    def leave_game(db: Session, game_id: int, user: User) -> dict:
        game = GameService.get_game(db, game_id)
        players = PlayerRepository.list_by_game(db, game_id)
        player = next((item for item in players if item.user_id == user.id), None)
        if not player:
            raise NotFoundError("Nu esti inscris in acest joc.")
        if game.status == "active":
            player.bankrupt = True
            if game.current_player_id == player.id:
                GameService._advance_turn(db, game)
        else:
            db.delete(player)
            remaining = [item for item in players if item.id != player.id]
            for index, item in enumerate(remaining):
                item.turn_order = index
            if not remaining:
                GameRepository.delete(db, game)
                db.commit()
                return {"message": "Jocul a fost sters deoarece lobby-ul a ramas gol."}
        db.commit()
        db.refresh(game)
        return GameService.frontend_game_summary(db, game)

    @staticmethod
    def start_game(db: Session, game_id: int, data: dict | None = None) -> Game:
        game = GameService.get_game(db, game_id)
        players = PlayerRepository.list_by_game(db, game_id)
        if game.status != "waiting":
            raise ConflictError("Jocul a fost deja pornit sau finalizat.")
        if not settings.min_players <= len(players) <= settings.max_players:
            raise ConflictError("Jocul trebuie sa aiba intre 2 si 6 jucatori.")

        defaults_from_lobby = {
            "playerCount": len(players),
            "initialMoney": players[0].money if players else settings.start_money,
            "maxRounds": game.max_rounds,
        }
        game_settings = _validated_settings({**defaults_from_lobby, **(data or {})})
        game.max_rounds = game_settings["max_rounds"]
        game.status = "active"
        game.round = 1
        game.current_player_id = players[0].id
        for player in players:
            player.money = game_settings["initial_money"]
            player.position = 0
            player.skipped_turns = 0
            player.bankrupt = False
            player.has_rolled = False

        db.commit()
        db.refresh(game)
        GameService._play_bot_turns(db, game)
        return game

    @staticmethod
    def update_settings(db: Session, game_id: int, data: dict) -> dict:
        game = GameService.get_game(db, game_id)
        if game.status != "waiting":
            raise ConflictError("Setarile pot fi schimbate doar inainte de start.")
        players = PlayerRepository.list_by_game(db, game_id)
        game_settings = _validated_settings({"playerCount": max(len(players), settings.min_players), **data})
        game.max_rounds = game_settings["max_rounds"]
        for index, player in enumerate(players):
            player.money = game_settings["initial_money"]
        db.commit()
        return {
            "gameId": game.id,
            "playerCount": len(players),
            "initialMoney": game_settings["initial_money"],
            "maxRounds": game.max_rounds,
        }

    @staticmethod
    def create_demo_game(db: Session, data: dict | None = None) -> dict:
        demo_name = "Demo Monopoly Timisoara"
        for game in GameRepository.list(db):
            if game.name == demo_name:
                GameRepository.delete(db, game)
        db.flush()
        game_settings = _validated_settings(
            {
                "playerCount": 2,
                "initialMoney": settings.start_money,
                "maxRounds": settings.max_rounds,
                **(data or {}),
            }
        )
        game = GameRepository.create(db, demo_name)
        game.status = "active"
        game.round = 1
        game.max_rounds = game_settings["max_rounds"]
        db.flush()
        players = []
        for index, name in enumerate(["Demo Player 1", "Demo Player 2"]):
            player = PlayerRepository.add_to_game(db, game.id, name, index, None)
            player.money = game_settings["initial_money"]
            players.append(player)
        db.flush()
        game.current_player_id = players[0].id
        GameService._log(db, game.id, players[0].id, "Demo reset: joc creat pentru prezentare.")
        db.commit()
        db.refresh(game)
        return {
            "gameId": game.id,
            "player1Id": players[0].id,
            "player2Id": players[1].id,
            "propertyId": PropertyRepository.list_catalog(db)[0].id,
            "state": GameService.frontend_state(db, game.id),
        }

    @staticmethod
    def roll_dice(db: Session, game_id: int, user: User | None = None) -> DiceRollRead:
        game = GameService._get_active_game(db, game_id)
        player = GameService._get_current_player(db, game)
        GameService._ensure_user_turn(player, user)
        if player.has_rolled:
            raise ConflictError("Ai dat deja cu zarul in aceasta tura.")

        if player.skipped_turns > 0:
            player.skipped_turns -= 1
            player.has_rolled = True
            db.commit()
            return DiceRollRead(
                dice_one=0,
                dice_two=0,
                total=0,
                old_position=player.position,
                new_position=player.position,
                tile_name=None,
                message=f"{player.name} sta tura aceasta.",
            )

        dice_one, dice_two = DiceService.roll_two_dice()
        base_total = dice_one + dice_two
        roll_multiplier = 2 if player.skipped_turns < 0 else 1
        if roll_multiplier > 1:
            player.skipped_turns = 0
        total = base_total * roll_multiplier
        tile_count = BoardRepository.count_tiles(db) or 40
        old_position = player.position
        new_position = (old_position + total) % tile_count
        passed_start = old_position + total >= tile_count

        player.position = new_position
        if passed_start:
            PaymentService.reward(player, settings.start_bonus)

        tile = BoardRepository.get_tile_by_position(db, player.position)
        message = f"{player.name} a dat {dice_one} si {dice_two}."
        if roll_multiplier > 1:
            message += f" Bicicleta libera dubleaza mutarea la {total} pasi."
        if tile:
            message += f" A ajuns la {tile.name}."
            message += GameService._apply_tile_effect(db, game, player, tile, dice_one)

        if not tile or tile.tile_type != "skip":
            player.has_rolled = True

        db.add(
            HistoryMove(
                game_id=game.id,
                player_id=player.id,
                from_position=old_position,
                to_position=player.position,
                dice_one=dice_one,
                dice_two=dice_two,
                description=message,
            )
        )
        db.commit()

        return DiceRollRead(
            dice_one=dice_one,
            dice_two=dice_two,
            total=total,
            old_position=old_position,
            new_position=player.position,
            tile_name=tile.name if tile else None,
            message=message,
        )

    @staticmethod
    def end_turn(db: Session, game_id: int, user: User | None = None) -> Game:
        game = GameService._get_active_game(db, game_id)
        player = GameService._get_current_player(db, game, allow_bankrupt=True)
        GameService._ensure_user_turn(player, user)
        if not player.has_rolled:
            raise ConflictError("Mai intai arunca zarurile.")
        GameService._advance_turn(db, game)
        db.commit()
        db.refresh(game)
        GameService._play_bot_turns(db, game)
        return game

    @staticmethod
    def buy_property(db: Session, game_id: int, property_id: int, user: User | None = None) -> GameOwnedProperty:
        game = GameService._get_active_game(db, game_id)
        player = GameService._get_current_player(db, game)
        GameService._ensure_user_turn(player, user)
        catalog_property = PropertyRepository.get_catalog_property(db, property_id)
        if not catalog_property:
            raise NotFoundError("Proprietatea nu exista.")
        if player.position != catalog_property.tile_position:
            raise ConflictError("Jucatorul nu se afla pe aceasta proprietate.")
        if PropertyRepository.get_owned(db, game_id, property_id):
            raise ConflictError("Proprietatea are deja proprietar.")
        if player.money < catalog_property.price:
            raise BadRequestError("Fonduri insuficiente.")

        player.money -= catalog_property.price
        owned = PropertyRepository.create_owned(db, game_id, property_id, player.id)
        db.commit()
        db.refresh(owned)
        return owned

    @staticmethod
    def purchase_property_for_player(db: Session, game_id: int, property_id: int, player_id: int) -> GameOwnedProperty:
        game = GameService.get_game(db, game_id)
        player = PlayerRepository.get(db, player_id)
        if not player or player.game_id != game.id:
            raise NotFoundError("Jucatorul nu exista in acest joc.")
        catalog_property = PropertyRepository.get_catalog_property(db, property_id)
        if not catalog_property:
            raise NotFoundError("Proprietatea nu exista.")
        if PropertyRepository.get_owned(db, game_id, property_id):
            raise ConflictError("Proprietatea are deja proprietar.")
        if player.money < catalog_property.price:
            raise BadRequestError("Fonduri insuficiente.")
        player.money -= catalog_property.price
        owned = PropertyRepository.create_owned(db, game_id, property_id, player.id)
        GameService._log(db, game.id, player.id, f"{player.name} a cumparat {catalog_property.name} pentru demo.")
        db.commit()
        db.refresh(owned)
        return owned

    @staticmethod
    def transfer_property(db: Session, game_id: int, property_id: int, from_player_id: int, to_player_id: int) -> GameOwnedProperty:
        GameService.get_game(db, game_id)
        from_player = PlayerRepository.get(db, from_player_id)
        to_player = PlayerRepository.get(db, to_player_id)
        if not from_player or from_player.game_id != game_id:
            raise NotFoundError("Jucatorul sursa nu exista in acest joc.")
        if not to_player or to_player.game_id != game_id:
            raise NotFoundError("Jucatorul destinatar nu exista in acest joc.")
        owned = PropertyRepository.get_owned(db, game_id, property_id)
        if not owned:
            raise NotFoundError("Proprietatea nu este detinuta in acest joc.")
        if owned.owner_player_id != from_player.id:
            raise ConflictError("Jucatorul sursa nu detine proprietatea.")
        owned.owner_player_id = to_player.id
        GameService._log(db, game_id, from_player.id, f"{from_player.name} a transferat {owned.property.name} catre {to_player.name}.")
        db.commit()
        db.refresh(owned)
        return owned

    @staticmethod
    def update_owned_property(db: Session, game_id: int, property_id: int, data: dict) -> GameOwnedProperty:
        GameService.get_game(db, game_id)
        owned = PropertyRepository.get_owned(db, game_id, property_id)
        if not owned:
            raise NotFoundError("Proprietatea nu este detinuta in acest joc.")
        if "ownerPlayerId" in data or "owner_player_id" in data:
            owner_id = int(data.get("ownerPlayerId") or data.get("owner_player_id"))
            owner = PlayerRepository.get(db, owner_id)
            if not owner or owner.game_id != game_id:
                raise NotFoundError("Noul proprietar nu exista in acest joc.")
            owned.owner_player_id = owner_id
        if "mortgaged" in data:
            owned.mortgaged = bool(data["mortgaged"])
        if "level" in data:
            level = int(data["level"])
            if level < 0 or level > owned.property.max_upgrades:
                raise BadRequestError("Nivelul proprietatii este invalid.")
            owned.level = level
        db.commit()
        db.refresh(owned)
        return owned

    @staticmethod
    def release_property(db: Session, game_id: int, property_id: int) -> dict:
        GameService.get_game(db, game_id)
        owned = PropertyRepository.get_owned(db, game_id, property_id)
        if not owned:
            raise NotFoundError("Proprietatea nu este detinuta in acest joc.")
        property_name = owned.property.name
        PropertyRepository.delete_owned(db, owned)
        db.commit()
        return {"message": f"Proprietatea {property_name} este libera.", "propertyId": property_id}

    @staticmethod
    def buy_current_property(db: Session, game_id: int, user: User | None = None) -> GameOwnedProperty:
        game = GameService._get_active_game(db, game_id)
        player = GameService._get_current_player(db, game)
        GameService._ensure_user_turn(player, user)
        tile = BoardRepository.get_tile_by_position(db, player.position)
        if not tile or tile.tile_type != "property" or not tile.property_catalog_id:
            raise ConflictError("Jucatorul curent nu se afla pe o proprietate cumparabila.")
        return GameService.buy_property(db, game_id, tile.property_catalog_id, user)

    @staticmethod
    def build_upgrade(db: Session, game_id: int, property_id: int, user: User | None = None) -> GameOwnedProperty:
        game = GameService._get_active_game(db, game_id)
        player = GameService._get_current_player(db, game)
        GameService._ensure_user_turn(player, user)
        owned = PropertyRepository.get_owned(db, game_id, property_id)
        if not owned:
            raise NotFoundError("Proprietatea nu este detinuta in acest joc.")
        if owned.owner_player_id != player.id:
            raise ConflictError("Doar proprietarul curent poate construi upgrade-uri.")
        if owned.level >= owned.property.max_upgrades:
            raise ConflictError("Limita de 3 upgrade-uri a fost atinsa.")
        if not GameService._has_monopoly(db, game_id, player.id, owned.property.color_group):
            raise ConflictError("Ai nevoie de toate proprietatile din categorie pentru upgrade.")
        if player.money < owned.property.upgrade_cost:
            raise BadRequestError("Fonduri insuficiente pentru upgrade.")

        player.money -= owned.property.upgrade_cost
        owned.level += 1
        db.commit()
        db.refresh(owned)
        return owned

    @staticmethod
    def calculate_rent(db: Session, game_id: int, property_id: int) -> int:
        owned = PropertyRepository.get_owned(db, game_id, property_id)
        if not owned:
            catalog_property = PropertyRepository.get_catalog_property(db, property_id)
            if not catalog_property:
                raise NotFoundError("Proprietatea nu exista.")
            return catalog_property.base_rent

        monopoly = GameService._has_monopoly(db, game_id, owned.owner_player_id, owned.property.color_group)
        return PaymentService.calculate_rent(owned.property.base_rent, owned.level, monopoly)

    @staticmethod
    def mortgage_property(db: Session, game_id: int, property_id: int, user: User | None = None) -> GameOwnedProperty:
        game = GameService._get_active_game(db, game_id)
        player = GameService._get_current_player(db, game)
        GameService._ensure_user_turn(player, user)
        owned = PropertyRepository.get_owned(db, game_id, property_id)
        if not owned:
            raise NotFoundError("Proprietatea nu este detinuta in acest joc.")
        if owned.owner_player_id != player.id:
            raise ConflictError("Doar proprietarul poate ipoteca proprietatea.")
        if owned.mortgaged:
            raise ConflictError("Proprietatea este deja ipotecata.")
        owned.mortgaged = True
        PaymentService.pay_mortgage(player, owned.property.price // 2)
        GameService._log(db, game.id, player.id, f"{player.name} a ipotecat {owned.property.name}.")
        db.commit()
        db.refresh(owned)
        return owned

    @staticmethod
    def pay_rent(db: Session, game_id: int, property_id: int, user: User | None = None) -> dict:
        game = GameService._get_active_game(db, game_id)
        player = GameService._get_current_player(db, game)
        GameService._ensure_user_turn(player, user)
        owned = PropertyRepository.get_owned(db, game_id, property_id)
        if not owned:
            raise ConflictError("Proprietatea nu are proprietar.")
        if owned.owner_player_id == player.id:
            raise ConflictError("Nu platesti chirie pentru propria proprietate.")
        owner = PlayerRepository.get(db, owned.owner_player_id)
        if not owner:
            raise NotFoundError("Proprietarul nu mai exista.")
        rent = GameService.calculate_rent(db, game_id, property_id)
        paid = PaymentService.transfer(player, owner, rent)
        GameService._log(db, game.id, player.id, f"{player.name} a platit chirie {paid} bani catre {owner.name}.")
        db.commit()
        return {"paid": paid, "rent": rent, "payer": player.name, "receiver": owner.name}

    @staticmethod
    def move_current_player(db: Session, game_id: int, data: dict, user: User | None = None) -> DiceRollRead:
        game = GameService._get_active_game(db, game_id)
        player = GameService._get_current_player(db, game)
        GameService._ensure_user_turn(player, user)
        tile_count = BoardRepository.count_tiles(db) or 40
        old_position = player.position
        if "position" in data:
            player.position = int(data["position"]) % tile_count
        else:
            player.position = (player.position + int(data.get("steps", 0))) % tile_count
        tile = BoardRepository.get_tile_by_position(db, player.position)
        message = f"{player.name} a fost mutat la {tile.name if tile else player.position}."
        GameService._log(db, game.id, player.id, message, old_position, player.position, 0, 0)
        db.commit()
        return DiceRollRead(
            dice_one=0,
            dice_two=0,
            total=0,
            old_position=old_position,
            new_position=player.position,
            tile_name=tile.name if tile else None,
            message=message,
        )

    @staticmethod
    def current_turn(db: Session, game_id: int) -> dict:
        game = GameService.get_game(db, game_id)
        player = PlayerRepository.get(db, game.current_player_id) if game.current_player_id else None
        return {
            "gameId": game.id,
            "round": game.round,
            "status": game.status,
            "currentPlayerId": player.id if player else None,
            "currentPlayerName": player.name if player else None,
            "hasRolled": player.has_rolled if player else False,
        }

    @staticmethod
    def update_player(db: Session, game_id: int, player_id: int, data: dict) -> GamePlayer:
        GameService.get_game(db, game_id)
        player = PlayerRepository.get(db, player_id)
        if not player or player.game_id != game_id:
            raise NotFoundError("Jucatorul nu exista in acest joc.")
        if "name" in data:
            name = str(data["name"]).strip()
            if not name:
                raise BadRequestError("Numele jucatorului nu poate fi gol.")
            player.name = name
        if "money" in data:
            player.money = int(data["money"])
        if "position" in data:
            tile_count = BoardRepository.count_tiles(db) or 40
            player.position = int(data["position"]) % tile_count
        if "bankrupt" in data:
            player.bankrupt = bool(data["bankrupt"])
        if "hasRolled" in data or "has_rolled" in data:
            player.has_rolled = bool(data.get("hasRolled", data.get("has_rolled")))
        db.commit()
        db.refresh(player)
        return player

    @staticmethod
    def remove_player(db: Session, game_id: int, player_id: int) -> dict:
        game = GameService.get_game(db, game_id)
        if game.status != "waiting":
            raise ConflictError("Jucatorii pot fi eliminati doar inainte de start.")
        player = PlayerRepository.get(db, player_id)
        if not player or player.game_id != game_id:
            raise NotFoundError("Jucatorul nu exista in acest joc.")
        db.delete(player)
        db.commit()
        return {"message": "Jucatorul a fost eliminat."}

    @staticmethod
    def payment_bank(db: Session, game_id: int, data: dict, user: User | None = None) -> dict:
        game = GameService._get_active_game(db, game_id)
        player = GameService._get_current_player(db, game)
        GameService._ensure_user_turn(player, user)
        amount = int(data.get("amount", 0))
        if amount <= 0:
            raise BadRequestError("Suma platita catre banca trebuie sa fie pozitiva.")
        PaymentService.pay_bank(player, amount)
        GameService._log(db, game.id, player.id, f"{player.name} a platit {amount} bani catre banca.")
        db.commit()
        return {"balance": player.money, "amount": amount}

    @staticmethod
    def payment_reward(db: Session, game_id: int, data: dict, user: User | None = None) -> dict:
        game = GameService._get_active_game(db, game_id)
        player = GameService._get_current_player(db, game)
        GameService._ensure_user_turn(player, user)
        amount = int(data.get("amount", settings.start_bonus))
        if amount <= 0:
            raise BadRequestError("Suma primita de la banca trebuie sa fie pozitiva.")
        PaymentService.reward(player, amount)
        GameService._log(db, game.id, player.id, f"{player.name} a primit {amount} bani de la banca.")
        db.commit()
        return {"balance": player.money, "amount": amount}

    @staticmethod
    def payment_transfer(db: Session, game_id: int, data: dict, user: User | None = None) -> dict:
        game = GameService._get_active_game(db, game_id)
        payer = GameService._get_current_player(db, game)
        GameService._ensure_user_turn(payer, user)
        receiver = PlayerRepository.get(db, int(data.get("receiverPlayerId") or data.get("receiver_player_id")))
        if not receiver or receiver.game_id != game_id:
            raise NotFoundError("Jucatorul destinatar nu exista in acest joc.")
        amount = int(data.get("amount", 0))
        if amount <= 0:
            raise BadRequestError("Suma transferata trebuie sa fie pozitiva.")
        paid = PaymentService.transfer(payer, receiver, amount)
        GameService._log(db, game.id, payer.id, f"{payer.name} a transferat {paid} bani catre {receiver.name}.")
        db.commit()
        return {"paid": paid, "payerBalance": payer.money, "receiverBalance": receiver.money}

    @staticmethod
    def draw_card(db: Session, game_id: int, user: User | None = None) -> dict:
        game = GameService._get_active_game(db, game_id)
        player = GameService._get_current_player(db, game)
        GameService._ensure_user_turn(player, user)
        result = EventService.draw_local_event(player, game)
        GameService._log(db, game.id, player.id, result["message"])
        db.commit()
        return result

    @staticmethod
    def apply_card(db: Session, game_id: int, card_id: str, user: User | None = None) -> dict:
        game = GameService._get_active_game(db, game_id)
        player = GameService._get_current_player(db, game)
        GameService._ensure_user_turn(player, user)
        event = GameService._get_local_event(card_id)
        if not event:
            raise NotFoundError("Cartea nu exista.") from None
        result = EventService.apply_local_event_card(player, game, event)
        GameService._log(db, game.id, player.id, result["message"])
        db.commit()
        return result

    @staticmethod
    def jail_send(db: Session, game_id: int) -> dict:
        game = GameService._get_active_game(db, game_id)
        player = GameService._get_current_player(db, game)
        jail_tile = next((tile for tile in BoardRepository.list_tiles(db) if tile.tile_type == "skip_turn"), None)
        old_position = player.position
        player.position = jail_tile.position if jail_tile else 30
        player.skipped_turns = max(player.skipped_turns, 1)
        message = f"{player.name} a fost trimis la {jail_tile.name if jail_tile else 'Penitenciar'}."
        GameService._log(db, game.id, player.id, message, old_position, player.position)
        db.commit()
        return {"message": message, "position": player.position}

    @staticmethod
    def jail_pay(db: Session, game_id: int, amount: int = 50) -> dict:
        game = GameService._get_active_game(db, game_id)
        player = GameService._get_current_player(db, game)
        if amount <= 0:
            raise BadRequestError("Cautiunea trebuie sa fie pozitiva.")
        PaymentService.pay_bank(player, amount)
        player.skipped_turns = 0
        message = f"{player.name} a platit cautiunea de {amount} bani."
        GameService._log(db, game.id, player.id, message)
        db.commit()
        return {"message": message, "balance": player.money}

    @staticmethod
    def jail_roll(db: Session, game_id: int) -> dict:
        game = GameService._get_active_game(db, game_id)
        player = GameService._get_current_player(db, game)
        dice_one, dice_two = DiceService.roll_two_dice()
        success = dice_one == dice_two
        if success:
            player.skipped_turns = 0
        message = f"{player.name} a dat {dice_one} si {dice_two}. {'Poate continua.' if success else 'Ramane pe loc.'}"
        GameService._log(db, game.id, player.id, message, player.position, player.position, dice_one, dice_two)
        db.commit()
        return {"dice1": dice_one, "dice2": dice_two, "success": success, "message": message}

    @staticmethod
    def create_trade(db: Session, game_id: int, data: dict) -> dict:
        game = GameService.get_game(db, game_id)
        trade_id = f"trade-{game.id}-{int(db.scalar(select(HistoryMove.id).order_by(HistoryMove.id.desc()).limit(1)) or 0) + 1}"
        players = PlayerRepository.list_by_game(db, game.id)
        player_id = game.current_player_id or (players[0].id if players else None)
        if player_id is None:
            raise ConflictError("Jocul nu are jucatori.")
        GameService._log(db, game.id, player_id, f"Oferta de trade {trade_id} a fost creata.")
        db.commit()
        return {"tradeId": trade_id, "status": "pending", "offer": data}

    @staticmethod
    def accept_trade(db: Session, game_id: int, trade_id: str) -> dict:
        game = GameService.get_game(db, game_id)
        players = PlayerRepository.list_by_game(db, game.id)
        player_id = game.current_player_id or (players[0].id if players else None)
        if player_id is None:
            raise ConflictError("Jocul nu are jucatori.")
        GameService._log(db, game.id, player_id, f"Oferta de trade {trade_id} a fost acceptata.")
        db.commit()
        return {"tradeId": trade_id, "status": "accepted"}

    @staticmethod
    def delete_trade(db: Session, game_id: int, trade_id: str) -> dict:
        game = GameService.get_game(db, game_id)
        players = PlayerRepository.list_by_game(db, game.id)
        player_id = game.current_player_id or (players[0].id if players else None)
        if player_id is None:
            raise ConflictError("Jocul nu are jucatori.")
        GameService._log(db, game.id, player_id, f"Oferta de trade {trade_id} a fost respinsa.")
        db.commit()
        return {"tradeId": trade_id, "status": "deleted"}

    @staticmethod
    def leaderboard(db: Session, game_id: int) -> list[LeaderboardEntryRead]:
        game = GameService.get_game(db, game_id)
        owned_properties = PropertyRepository.list_owned_by_game(db, game.id)
        values_by_player: dict[int, int] = {}
        for owned in owned_properties:
            value = owned.property.price + owned.level * owned.property.upgrade_cost
            values_by_player[owned.owner_player_id] = values_by_player.get(owned.owner_player_id, 0) + value

        entries = [
            LeaderboardEntryRead(
                player_id=player.id,
                name=player.name,
                money=player.money,
                properties_value=values_by_player.get(player.id, 0),
                total_value=player.money + values_by_player.get(player.id, 0),
                bankrupt=player.bankrupt,
            )
            for player in PlayerRepository.list_by_game(db, game.id)
        ]
        return sorted(entries, key=lambda item: item.total_value, reverse=True)

    @staticmethod
    def history(db: Session, game_id: int) -> list[HistoryMove]:
        GameService.get_game(db, game_id)
        return list(db.scalars(select(HistoryMove).where(HistoryMove.game_id == game_id).order_by(HistoryMove.created_at)).all())

    @staticmethod
    def frontend_game_summary(db: Session, game: Game, players: Optional[list[GamePlayer]] = None) -> dict:
        players = players if players is not None else PlayerRepository.list_by_game(db, game.id)
        current_player = PlayerRepository.get(db, game.current_player_id) if game.current_player_id else None
        return {
            "id": game.id,
            "gameId": str(game.id),
            "code": GameService.game_code(game.id),
            "status": game.status.upper(),
            "players": [player.name for player in players],
            "turn": current_player.name if current_player else "-",
        }

    @staticmethod
    def frontend_state(db: Session, game_id: int) -> dict:
        game = GameService.get_game(db, game_id)
        players = PlayerRepository.list_by_game(db, game.id)
        current_player = PlayerRepository.get(db, game.current_player_id) if game.current_player_id else None
        last_move = db.scalar(
            select(HistoryMove).where(HistoryMove.game_id == game.id).order_by(HistoryMove.created_at.desc()).limit(1)
        )
        last_roll = db.scalar(
            select(HistoryMove)
            .where(HistoryMove.game_id == game.id, HistoryMove.dice_one > 0, HistoryMove.dice_two > 0)
            .order_by(HistoryMove.created_at.desc())
            .limit(1)
        )
        latest_event_move = db.scalar(
            select(HistoryMove)
            .where(HistoryMove.game_id == game.id, HistoryMove.description.contains("Eveniment local:"))
            .order_by(HistoryMove.created_at.desc())
            .limit(1)
        )
        latest_event_cards = EventService.cards_from_message(latest_event_move.description if latest_event_move else None)
        latest_event_player = PlayerRepository.get(db, latest_event_move.player_id) if latest_event_move else None
        owned_properties = PropertyRepository.list_owned_by_game(db, game.id)
        recent_moves = list(
            db.scalars(
                select(HistoryMove)
                .where(HistoryMove.game_id == game.id)
                .order_by(HistoryMove.created_at.desc(), HistoryMove.id.desc())
                .limit(8)
            ).all()
        )
        player_names_by_id = {player.id: player.name for player in players}
        leaderboard_entries = GameService.leaderboard(db, game.id)
        winner_entry = next((entry for entry in leaderboard_entries if entry.player_id == game.winner_player_id), None)
        if not winner_entry and game.status == "finished" and leaderboard_entries:
            winner_entry = leaderboard_entries[0]

        return {
            "id": game.id,
            "gameId": str(game.id),
            "code": GameService.game_code(game.id),
            "players": [
                {
                    "id": player.id,
                    "playerId": player.id,
                    "userId": player.user_id,
                    "username": player.name,
                    "name": player.name,
                    "position": player.position,
                    "money": player.money,
                    "color": PLAYER_COLORS[index % len(PLAYER_COLORS)],
                    "bankrupt": player.bankrupt,
                    "isBot": player.user_id is None,
                    "hasRolled": player.has_rolled,
                    "pendingDoubleRoll": player.skipped_turns < 0,
                    "skippedTurns": max(player.skipped_turns, 0),
                }
                for index, player in enumerate(players)
            ],
            "properties": [
                {
                    "id": owned.id,
                    "propertyId": owned.property_id,
                    "ownerPlayerId": owned.owner_player_id,
                    "ownerName": owned.owner.name if owned.owner else None,
                    "level": owned.level,
                    "name": owned.property.name,
                    "position": owned.property.tile_position,
                }
                for owned in owned_properties
            ],
            "currentPlayerTurn": current_player.name if current_player else None,
            "diceResults": [last_roll.dice_one, last_roll.dice_two] if last_roll else [1, 1],
            "gameStatus": game.status.upper(),
            "round": game.round,
            "maxRounds": game.max_rounds,
            "winnerPlayerId": game.winner_player_id,
            "winnerName": winner_entry.name if winner_entry else None,
            "leaderboard": [
                {
                    "playerId": entry.player_id,
                    "name": entry.name,
                    "money": entry.money,
                    "propertiesValue": entry.properties_value,
                    "totalValue": entry.total_value,
                    "bankrupt": entry.bankrupt,
                }
                for entry in leaderboard_entries
            ],
            "lastEvent": last_move.description if last_move else None,
            "eventCards": EventService.list_local_events(),
            "latestEventCards": latest_event_cards,
            "latestEvent": {
                "playerId": latest_event_move.player_id,
                "playerName": latest_event_player.name if latest_event_player else None,
                "description": latest_event_move.description,
                "cards": latest_event_cards,
            }
            if latest_event_move
            else None,
            "eventHistory": [
                {
                    "id": move.id,
                    "description": move.description,
                }
                for move in db.scalars(
                    select(HistoryMove)
                    .where(HistoryMove.game_id == game.id, HistoryMove.description.contains("Eveniment local:"))
                    .order_by(HistoryMove.created_at.desc())
                    .limit(5)
                ).all()
            ],
            "recentActions": [
                {
                    "id": move.id,
                    "playerId": move.player_id,
                    "playerName": player_names_by_id.get(move.player_id),
                    "description": move.description,
                    "dice": [move.dice_one, move.dice_two],
                }
                for move in recent_moves
            ],
            "tiles": [
                {
                    "id": tile.position,
                    "position": tile.position,
                    "name": tile.name,
                    "type": tile.tile_type,
                    "amount": tile.amount,
                    "effect": tile.effect,
                    "property": {
                        "id": tile.property_catalog.id,
                        "price": tile.property_catalog.price,
                        "baseRent": tile.property_catalog.base_rent,
                        "upgradeCost": tile.property_catalog.upgrade_cost,
                        "colorGroup": tile.property_catalog.color_group,
                    }
                    if tile.property_catalog
                    else None,
                }
                for tile in BoardRepository.list_tiles(db)
            ],
        }

    @staticmethod
    def _get_active_game(db: Session, game_id: int) -> Game:
        game = GameService.get_game(db, game_id)
        if game.status != "active":
            raise ConflictError("Jocul nu este activ.")
        return game

    @staticmethod
    def _get_current_player(db: Session, game: Game, allow_bankrupt: bool = False) -> GamePlayer:
        if not game.current_player_id:
            raise ConflictError("Jocul nu are un jucator curent.")
        player = PlayerRepository.get(db, game.current_player_id)
        if not player or (player.bankrupt and not allow_bankrupt):
            raise ConflictError("Jucatorul curent nu este disponibil.")
        return player

    @staticmethod
    def _ensure_user_turn(player: GamePlayer, user: User | None) -> None:
        if user is None:
            return
        if player.user_id is None:
            raise ConflictError("Botul isi joaca singur tura.")
        if player.user_id != user.id:
            raise ConflictError("Nu este randul tau.")

    @staticmethod
    def _apply_tile_effect(db: Session, game: Game, player: GamePlayer, tile, dice_one: int) -> str:
        if tile.tile_type == "property" and tile.property_catalog_id:
            return GameService._apply_property_tile(db, game, player, tile.property_catalog_id)
        if tile.tile_type == "tax":
            PaymentService.pay_bank(player, tile.amount)
            return f" Plateste taxa de {tile.amount} bani."
        if tile.tile_type == "event":
            return " " + EventService.apply_local_event(player, game)
        if tile.tile_type == "skip":
            player.has_rolled = False
            return " Canalul Bega iti permite sa mai arunci o data."
        if tile.tile_type == "skip_turn":
            player.skipped_turns += 1
            return " Bastionul Theresia te tine o tura pe loc."
        if tile.effect == "move_back_one_die":
            tile_count = BoardRepository.count_tiles(db) or 40
            player.position = (player.position - dice_one) % tile_count
            return f" Catedrala te trimite inapoi {dice_one} pozitii."
        return ""

    @staticmethod
    def _advance_turn(db: Session, game: Game) -> None:
        active_players = PlayerRepository.list_by_game(db, game.id, include_bankrupt=False)
        if len(active_players) <= 1:
            game.status = "finished"
            game.winner_player_id = active_players[0].id if active_players else None
            return

        all_players = PlayerRepository.list_by_game(db, game.id)
        current_player = next((player for player in all_players if player.id == game.current_player_id), None)
        if current_player:
            current_player.has_rolled = False

        current_index = next((index for index, player in enumerate(active_players) if player.id == game.current_player_id), None)
        next_index = 0 if current_index is None else (current_index + 1) % len(active_players)
        if current_index is not None and next_index == 0:
            game.round += 1

        if game.round > game.max_rounds:
            GameService._finish_by_leaderboard(db, game)
        else:
            game.current_player_id = active_players[next_index].id

    @staticmethod
    def _play_bot_turns(db: Session, game: Game) -> None:
        safety = settings.max_players * 4
        while game.status == "active" and safety > 0:
            safety -= 1
            player = PlayerRepository.get(db, game.current_player_id) if game.current_player_id else None
            if not player or player.user_id is not None:
                break
            while game.status == "active" and not player.has_rolled:
                GameService.roll_dice(db, game.id)
                db.refresh(player)
                if not player.bankrupt:
                    GameService._bot_buy_if_possible(db, game, player)
                db.refresh(game)
            db.refresh(player)
            GameService._advance_turn(db, game)
            db.commit()
            db.refresh(game)

    @staticmethod
    def _bot_buy_if_possible(db: Session, game: Game, player: GamePlayer) -> None:
        tile = BoardRepository.get_tile_by_position(db, player.position)
        if not tile or tile.tile_type != "property" or not tile.property_catalog_id:
            return
        if PropertyRepository.get_owned(db, game.id, tile.property_catalog_id):
            return
        if player.money >= tile.property_catalog.price:
            player.money -= tile.property_catalog.price
            PropertyRepository.create_owned(db, game.id, tile.property_catalog_id, player.id)
            GameService._log(db, game.id, player.id, f"{player.name} a cumparat {tile.name}.")

    @staticmethod
    def _apply_property_tile(db: Session, game: Game, player: GamePlayer, property_id: int) -> str:
        owned = PropertyRepository.get_owned(db, game.id, property_id)
        if not owned:
            return " Proprietatea este libera si poate fi cumparata."
        if owned.owner_player_id == player.id:
            return " Este proprietatea ta."

        owner = PlayerRepository.get(db, owned.owner_player_id)
        if not owner:
            return ""

        monopoly = GameService._has_monopoly(db, game.id, owner.id, owned.property.color_group)
        rent = PaymentService.calculate_rent(owned.property.base_rent, owned.level, monopoly)
        paid = PaymentService.transfer(player, owner, rent)
        return f" Platesti chirie {paid} bani catre {owner.name}."

    @staticmethod
    def _log(
        db: Session,
        game_id: int,
        player_id: int,
        description: str,
        from_position: int = 0,
        to_position: int = 0,
        dice_one: int = 0,
        dice_two: int = 0,
    ) -> None:
        db.add(
            HistoryMove(
                game_id=game_id,
                player_id=player_id,
                from_position=from_position,
                to_position=to_position,
                dice_one=dice_one,
                dice_two=dice_two,
                description=description,
            )
        )

    @staticmethod
    def _has_monopoly(db: Session, game_id: int, owner_player_id: int, color_group: str) -> bool:
        catalog_properties = PropertyRepository.list_by_color_group(db, color_group)
        owned_properties = PropertyRepository.list_owned_by_game(db, game_id)
        owner_property_ids = {
            owned.property_id for owned in owned_properties if owned.owner_player_id == owner_player_id and not owned.mortgaged
        }
        return bool(catalog_properties) and all(item.id in owner_property_ids for item in catalog_properties)

    @staticmethod
    def _get_local_event(card_id: str) -> dict | None:
        clean_card_id = str(card_id).strip()
        if clean_card_id.isdigit():
            index = int(clean_card_id)
            if 0 <= index < len(LOCAL_EVENTS):
                return LOCAL_EVENTS[index]
        return next((event for event in LOCAL_EVENTS if event["id"] == clean_card_id), None)

    @staticmethod
    def _finish_by_leaderboard(db: Session, game: Game) -> None:
        entries = GameService.leaderboard(db, game.id)
        game.status = "finished"
        game.winner_player_id = entries[0].player_id if entries else None
