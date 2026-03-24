"""User endpoints: register, login, current user, update."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.db.database import UserRecord, db
from app.services.auth import create_token, hash_password, verify_password
from app.services.dependencies import get_current_user

router = APIRouter()


def _user_response(user: UserRecord, token: str) -> dict:
    return {
        "user": {
            "email": user.email,
            "token": token,
            "username": user.username,
            "bio": user.bio,
            "image": user.image,
        }
    }


def _validate_required(value: object, name: str) -> str:
    """Validate that a field is a non-empty string. Returns stripped value."""
    if not value or (isinstance(value, str) and not value.strip()):
        raise HTTPException(status_code=422, detail=f"{name} is required")
    return str(value).strip() if isinstance(value, str) else str(value)


def _extract_envelope(body: dict, key: str) -> dict:
    data = body.get(key)
    if not data:
        raise HTTPException(status_code=422, detail=f"Missing {key} data")
    return data


@router.post("/api/users", status_code=201)
def register(body: dict) -> dict:
    user_data = _extract_envelope(body, "user")
    username = _validate_required(user_data.get("username"), "username")
    email = _validate_required(user_data.get("email"), "email")
    password = _validate_required(user_data.get("password"), "password")

    if db.find_user_by_username(username):
        raise HTTPException(status_code=409, detail="username already taken")
    if db.find_user_by_email(email):
        raise HTTPException(status_code=409, detail="email already taken")

    user = db.add_user(username=username, email=email, password_hash=hash_password(password))
    return _user_response(user, create_token(user.id))


@router.post("/api/users/login")
def login(body: dict) -> dict:
    user_data = _extract_envelope(body, "user")
    email = _validate_required(user_data.get("email"), "email")
    password = _validate_required(user_data.get("password"), "password")

    user = db.find_user_by_email(email)
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return _user_response(user, create_token(user.id))


@router.get("/api/user")
def get_current(user: UserRecord = Depends(get_current_user)) -> dict:
    return _user_response(user, create_token(user.id))


def _normalize_optional_string(value: object) -> str | None:
    """Empty strings become None; non-empty strings stay."""
    if value is None:
        return None
    return None if isinstance(value, str) and not value.strip() else value  # type: ignore[return-value]


def _check_unique(field: str, new_val: str, current_val: str) -> None:
    """Raise 409 if new value collides with an existing one (case-insensitive)."""
    if new_val.lower() == current_val.lower():
        return
    finder = db.find_user_by_username if field == "username" else db.find_user_by_email
    if finder(new_val):
        raise HTTPException(status_code=409, detail=f"{field} already taken")


@router.put("/api/user")
def update_user(body: dict, user: UserRecord = Depends(get_current_user)) -> dict:
    user_data = _extract_envelope(body, "user")
    updates: dict[str, str | None] = {}

    if "username" in user_data:
        username = _validate_required(user_data["username"], "username")
        _check_unique("username", username, user.username)
        updates["username"] = username

    if "email" in user_data:
        email = _validate_required(user_data["email"], "email")
        _check_unique("email", email, user.email)
        updates["email"] = email.lower()

    if "password" in user_data and user_data["password"]:
        updates["password_hash"] = hash_password(user_data["password"])

    for field in ("bio", "image"):
        if field in user_data:
            updates[field] = _normalize_optional_string(user_data[field])

    if updates:
        db.update_user(user.id, **updates)

    return _user_response(user, create_token(user.id))
