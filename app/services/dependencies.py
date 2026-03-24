"""FastAPI dependencies for authentication."""

from __future__ import annotations

import jwt as pyjwt
from fastapi import HTTPException, Request

from app.db.database import UserRecord, db
from app.services.auth import decode_token


def _extract_token(request: Request) -> str:
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(status_code=401, detail="Missing authorization header")
    parts = auth_header.split(" ", 1)
    if len(parts) != 2 or parts[0] != "Bearer":
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    return parts[1]


def _decode_and_get_user(token: str) -> UserRecord:
    try:
        user_id = decode_token(token)
    except (pyjwt.PyJWTError, ValueError, KeyError) as err:
        raise HTTPException(status_code=401, detail="Invalid or expired token") from err
    user = db.find_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user


def get_current_user(request: Request) -> UserRecord:
    """Require valid auth. Raises 401 on any failure."""
    return _decode_and_get_user(_extract_token(request))


def get_optional_user(request: Request) -> UserRecord | None:
    """Return user if auth header present, None if absent. Raises 401 if token invalid."""
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        return None
    parts = auth_header.split(" ", 1)
    if len(parts) != 2 or parts[0] != "Bearer":
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    return _decode_and_get_user(parts[1])
