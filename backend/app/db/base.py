from app.db.database import Base

# Imported so Alembic and create_all can discover all SQLAlchemy models.
from app.models.board_tile import BoardTile  # noqa: F401
from app.models.game_player import GamePlayer  # noqa: F401
from app.models.game import Game  # noqa: F401
from app.models.game_owned_property import GameOwnedProperty  # noqa: F401
from app.models.history_move import HistoryMove  # noqa: F401
from app.models.property_catalog import PropertyCatalog  # noqa: F401
from app.models.refresh_token import RefreshToken  # noqa: F401
from app.models.user import User  # noqa: F401

__all__ = ["Base"]
