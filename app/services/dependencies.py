"""FastAPI dependencies for authentication."""

from __future__ import annotations

from fastapi import Depends, HTTPException, Request

import jwt as pyjwt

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


def get_current_user(request: Request) -> UserRecord:
    token = _extract_token(request)
    try:
        user_id = decode_token(token)
    except (pyjwt.PyJWTError, ValueError, KeyError):
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user = db.find_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user


def get_optional_user(request: Request) -> UserRecord | None:
    """Returns the authenticated user if a valid token is present, None otherwise."""
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        return None

    parts = auth_header.split(" ", 1)
    if len(parts) != 2 or parts[0] != "Bearer":
        return None

    try:
        user_id = decode_token(parts[1])
    except (pyjwt.PyJWTError, ValueError, KeyError):
        return None

    return db.find_user_by_id(user_id)
