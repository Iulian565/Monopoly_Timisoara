from typing import Annotated, Optional

from fastapi import APIRouter, Body, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.db.database import get_db
from app.models.user import User
from app.schemas.auth_schema import LoginRequest, LogoutRequest, RefreshTokenRequest, RegisterRequest, TokenPair
from app.schemas.user_schema import UserRead
from app.services.auth_service import AuthService


router = APIRouter(prefix="/auth", tags=["auth"])


def _set_auth_cookies(response: Response, token_pair: TokenPair) -> None:
    response.set_cookie(
        "accessToken",
        token_pair.access_token,
        max_age=settings.access_token_expire_minutes * 60,
        httponly=False,
        secure=settings.auth_cookie_secure,
        samesite="lax",
    )
    response.set_cookie(
        "refreshToken",
        token_pair.refresh_token,
        max_age=settings.refresh_token_expire_days * 24 * 60 * 60,
        httponly=False,
        secure=settings.auth_cookie_secure,
        samesite="lax",
    )


def _clear_auth_cookies(response: Response) -> None:
    response.delete_cookie("accessToken")
    response.delete_cookie("refreshToken")


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, db: Annotated[Session, Depends(get_db)]):
    return AuthService.register(db, data)


@router.post("/login", response_model=TokenPair)
def login(data: LoginRequest, response: Response, db: Annotated[Session, Depends(get_db)]):
    token_pair = AuthService.login(db, data)
    _set_auth_cookies(response, token_pair)
    return token_pair


@router.post("/refresh-token", response_model=TokenPair)
def refresh_token(
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    data: Optional[RefreshTokenRequest] = Body(default=None),
):
    refresh_token_value = data.refresh_token if data else request.cookies.get("refreshToken")
    token_pair = AuthService.refresh(db, refresh_token_value)
    _set_auth_cookies(response, token_pair)
    return token_pair


@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
    data: Optional[LogoutRequest] = Body(default=None),
):
    refresh_token_value = data.refresh_token if data and data.refresh_token else request.cookies.get("refreshToken")
    AuthService.logout(db, refresh_token_value)
    _clear_auth_cookies(response)
    return {"message": "Sesiune incheiata cu succes."}


@router.get("/me", response_model=UserRead)
def me(current_user: Annotated[User, Depends(get_current_user)]):
    return current_user


@router.get("/verify")
def verify(current_user: Annotated[User, Depends(get_current_user)]):
    return {"message": "Token valid.", "username": current_user.username, "userId": current_user.id}
