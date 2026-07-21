from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models.board_tile import BoardTile
from app.models.game import Game
from app.models.property_catalog import PropertyCatalog


PROPERTY_DATA = [
    {"name": "Cetate", "color_group": "brown", "price": 60, "base_rent": 6, "upgrade_cost": 30, "tile_position": 1},
    {"name": "Cetate", "color_group": "brown", "price": 60, "base_rent": 6, "upgrade_cost": 30, "tile_position": 3},
    {"name": "Iosefin", "color_group": "sky", "price": 100, "base_rent": 10, "upgrade_cost": 50, "tile_position": 6},
    {"name": "Iosefin", "color_group": "sky", "price": 100, "base_rent": 10, "upgrade_cost": 50, "tile_position": 8},
    {"name": "Iosefin", "color_group": "sky", "price": 120, "base_rent": 12, "upgrade_cost": 60, "tile_position": 9},
    {"name": "Fabric", "color_group": "pink", "price": 140, "base_rent": 14, "upgrade_cost": 70, "tile_position": 11},
    {"name": "Fabric", "color_group": "pink", "price": 140, "base_rent": 14, "upgrade_cost": 70, "tile_position": 13},
    {"name": "Fabric", "color_group": "pink", "price": 160, "base_rent": 16, "upgrade_cost": 80, "tile_position": 14},
    {"name": "Elisabetin", "color_group": "orange", "price": 180, "base_rent": 18, "upgrade_cost": 90, "tile_position": 16},
    {"name": "Elisabetin", "color_group": "orange", "price": 180, "base_rent": 18, "upgrade_cost": 90, "tile_position": 18},
    {"name": "Elisabetin", "color_group": "orange", "price": 200, "base_rent": 20, "upgrade_cost": 100, "tile_position": 19},
    {"name": "Mehala", "color_group": "red", "price": 220, "base_rent": 22, "upgrade_cost": 110, "tile_position": 21},
    {"name": "Mehala", "color_group": "red", "price": 220, "base_rent": 22, "upgrade_cost": 110, "tile_position": 23},
    {"name": "Mehala", "color_group": "red", "price": 240, "base_rent": 24, "upgrade_cost": 120, "tile_position": 24},
    {"name": "Complex", "color_group": "yellow", "price": 260, "base_rent": 26, "upgrade_cost": 130, "tile_position": 26},
    {"name": "Complex", "color_group": "yellow", "price": 260, "base_rent": 26, "upgrade_cost": 130, "tile_position": 27},
    {"name": "Complex", "color_group": "yellow", "price": 280, "base_rent": 28, "upgrade_cost": 140, "tile_position": 29},
    {"name": "Centru", "color_group": "green", "price": 300, "base_rent": 30, "upgrade_cost": 150, "tile_position": 31},
    {"name": "Centru", "color_group": "green", "price": 300, "base_rent": 30, "upgrade_cost": 150, "tile_position": 32},
    {"name": "Centru", "color_group": "green", "price": 320, "base_rent": 32, "upgrade_cost": 160, "tile_position": 34},
    {"name": "Giroc", "color_group": "blue", "price": 350, "base_rent": 35, "upgrade_cost": 175, "tile_position": 37},
    {"name": "Giroc", "color_group": "blue", "price": 400, "base_rent": 40, "upgrade_cost": 200, "tile_position": 39},
]


TILE_DATA = [
    {"position": 0, "name": "START", "tile_type": "start", "amount": 200, "effect": "start_bonus"},
    {"position": 1, "name": "Cetate", "tile_type": "property"},
    {"position": 2, "name": "Parcul Rozelor", "tile_type": "event", "effect": "local_event"},
    {"position": 3, "name": "Cetate", "tile_type": "property"},
    {"position": 4, "name": "Freidorf", "tile_type": "tax", "amount": 80, "effect": "road_tax"},
    {"position": 5, "name": "Canalul Bega", "tile_type": "skip", "effect": "roll_again"},
    {"position": 6, "name": "Iosefin", "tile_type": "property"},
    {"position": 7, "name": "Piata Unirii", "tile_type": "event", "effect": "local_event"},
    {"position": 8, "name": "Iosefin", "tile_type": "property"},
    {"position": 9, "name": "Iosefin", "tile_type": "property"},
    {"position": 10, "name": "Piata Libertatii", "tile_type": "tax", "amount": 100, "effect": "feed_the_birds_tax"},
    {"position": 11, "name": "Fabric", "tile_type": "property"},
    {"position": 12, "name": "Canalul Bega", "tile_type": "skip", "effect": "roll_again"},
    {"position": 13, "name": "Fabric", "tile_type": "property"},
    {"position": 14, "name": "Fabric", "tile_type": "property"},
    {"position": 15, "name": "Freidorf", "tile_type": "tax", "amount": 100, "effect": "road_tax"},
    {"position": 16, "name": "Elisabetin", "tile_type": "property"},
    {"position": 17, "name": "Piata Victoriei", "tile_type": "event", "effect": "local_event"},
    {"position": 18, "name": "Elisabetin", "tile_type": "property"},
    {"position": 19, "name": "Elisabetin", "tile_type": "property"},
    {"position": 20, "name": "Catedrala Sf 3 Ierarhi", "tile_type": "special", "effect": "move_back_one_die"},
    {"position": 21, "name": "Mehala", "tile_type": "property"},
    {"position": 22, "name": "Parcul Copiilor", "tile_type": "event", "effect": "local_event"},
    {"position": 23, "name": "Mehala", "tile_type": "property"},
    {"position": 24, "name": "Mehala", "tile_type": "property"},
    {"position": 25, "name": "Canalul Bega", "tile_type": "skip", "effect": "roll_again"},
    {"position": 26, "name": "Complex", "tile_type": "property"},
    {"position": 27, "name": "Complex", "tile_type": "property"},
    {"position": 28, "name": "Aquatim", "tile_type": "tax", "amount": 50, "effect": "water_tax"},
    {"position": 29, "name": "Complex", "tile_type": "property"},
    {"position": 30, "name": "Bastionul Theresia", "tile_type": "skip_turn", "effect": "skip_next_turn"},
    {"position": 31, "name": "Centru", "tile_type": "property"},
    {"position": 32, "name": "Centru", "tile_type": "property"},
    {"position": 33, "name": "Parcul Rozelor", "tile_type": "event", "effect": "local_event"},
    {"position": 34, "name": "Centru", "tile_type": "property"},
    {"position": 35, "name": "Canalul Bega", "tile_type": "skip", "effect": "roll_again"},
    {"position": 36, "name": "Palatul Culturii", "tile_type": "event", "effect": "local_event"},
    {"position": 37, "name": "Giroc", "tile_type": "property"},
    {"position": 38, "name": "PPC", "tile_type": "tax", "amount": 100, "effect": "electricity_tax"},
    {"position": 39, "name": "Giroc", "tile_type": "property"},
]


def _sync_board_data(db: Session) -> None:
    properties_by_position: dict[int, PropertyCatalog] = {}
    for item in PROPERTY_DATA:
        catalog_property = db.scalar(select(PropertyCatalog).where(PropertyCatalog.tile_position == item["tile_position"]))
        if catalog_property:
            catalog_property.name = item["name"]
            catalog_property.color_group = item["color_group"]
            catalog_property.price = item["price"]
            catalog_property.base_rent = item["base_rent"]
            catalog_property.upgrade_cost = item["upgrade_cost"]
        else:
            catalog_property = PropertyCatalog(**item)
            db.add(catalog_property)
            db.flush()
        properties_by_position[item["tile_position"]] = catalog_property

    for item in TILE_DATA:
        tile = db.scalar(select(BoardTile).where(BoardTile.position == item["position"]))
        property_catalog = properties_by_position.get(item["position"])
        if tile:
            tile.name = item["name"]
            tile.tile_type = item["tile_type"]
            tile.amount = item.get("amount", 0)
            tile.effect = item.get("effect")
            tile.property_catalog_id = property_catalog.id if property_catalog else None
        else:
            db.add(
                BoardTile(
                    **item,
                    property_catalog_id=property_catalog.id if property_catalog else None,
                )
            )


def seed_database(db: Session) -> None:
    existing_tiles = int(db.scalar(select(func.count(BoardTile.id))) or 0)
    if existing_tiles == len(TILE_DATA):
        _sync_board_data(db)
        db.commit()
        return

    existing_games = int(db.scalar(select(func.count(Game.id))) or 0)
    if existing_tiles and existing_games:
        _sync_board_data(db)
        db.commit()
        return

    if existing_tiles:
        db.execute(delete(BoardTile))
        db.execute(delete(PropertyCatalog))
        db.commit()

    _sync_board_data(db)
    db.commit()
