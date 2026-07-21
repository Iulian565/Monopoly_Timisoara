from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import (
    routes_auth,
    routes_board,
    routes_cards,
    routes_game_settings,
    routes_games,
    routes_players,
    routes_properties,
    routes_users,
)
from app.core.config import settings
from app.core.exceptions import AppException, app_exception_handler
from app.db import base as _base  # noqa: F401
from app.db.database import SessionLocal, init_db
from app.db.seed import seed_database
from app.ws import routes_ws


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_exception_handler(AppException, app_exception_handler)

app.include_router(routes_auth.router, prefix=settings.api_prefix)
app.include_router(routes_board.router, prefix=settings.api_prefix)
app.include_router(routes_cards.router, prefix=settings.api_prefix)
app.include_router(routes_game_settings.router, prefix=settings.api_prefix)
app.include_router(routes_games.router, prefix=settings.api_prefix)
app.include_router(routes_players.router, prefix=settings.api_prefix)
app.include_router(routes_properties.router, prefix=settings.api_prefix)
app.include_router(routes_users.router, prefix=settings.api_prefix)
app.include_router(routes_ws.router, prefix=settings.api_prefix)


@app.get("/")
def health_check():
    return {"name": settings.app_name, "status": "ok"}
