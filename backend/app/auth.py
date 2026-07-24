import secrets

from fastapi import Depends, HTTPException, Request, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.seed import verify_password

SESSION_COOKIE = "pm_session"
SESSION_MAX_AGE = 60 * 60 * 24 * 7

sessions: dict[str, str] = {}


class LoginRequest(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    username: str


def authenticate(db: Session, username: str, password: str) -> str | None:
    user = db.scalar(select(User).where(User.username == username))
    if user is None:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user.username


def create_session(username: str) -> str:
    token = secrets.token_urlsafe(32)
    sessions[token] = username
    return token


def get_username_from_token(token: str | None) -> str | None:
    if not token:
        return None
    return sessions.get(token)


def delete_session(token: str | None) -> None:
    if token:
        sessions.pop(token, None)


def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=SESSION_MAX_AGE,
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(key=SESSION_COOKIE, path="/")


def get_current_user(request: Request, db: Session = Depends(get_db)) -> str:
    username = get_username_from_token(request.cookies.get(SESSION_COOKIE))
    if not username:
        raise HTTPException(status_code=401, detail="Not authenticated")

    user = db.scalar(select(User).where(User.username == username))
    if user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")

    return username


CurrentUser = Depends(get_current_user)
