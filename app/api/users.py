"""User endpoints: register, login, current user."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.db.database import db
from app.services.auth import hash_password, verify_password, create_token
from app.services.dependencies import get_current_user
from app.db.database import UserRecord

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


def _error_response(messages: list[str]) -> dict:
    return {"errors": {"body": messages}}


@router.post("/api/users", status_code=201)
def register(body: dict):
    user_data = body.get("user")
    if not user_data:
        raise HTTPException(status_code=422, detail="Missing user data")

    username = user_data.get("username")
    email = user_data.get("email")
    password = user_data.get("password")

    # Validate required fields
    errors = []
    if not username or (isinstance(username, str) and not username.strip()):
        errors.append("username is required")
    if not email or (isinstance(email, str) and not email.strip()):
        errors.append("email is required")
    if not password or (isinstance(password, str) and not password.strip()):
        errors.append("password is required")

    if errors:
        raise HTTPException(status_code=422, detail=errors)

    username = username.strip()
    email = email.strip()

    # Check uniqueness (case-insensitive)
    if db.find_user_by_username(username):
        raise HTTPException(status_code=409, detail="username already taken")
    if db.find_user_by_email(email):
        raise HTTPException(status_code=409, detail="email already taken")

    password_hash = hash_password(password)
    user = db.add_user(username=username, email=email, password_hash=password_hash)
    token = create_token(user.id)
    return _user_response(user, token)


@router.post("/api/users/login")
def login(body: dict):
    user_data = body.get("user")
    if not user_data:
        raise HTTPException(status_code=422, detail="Missing user data")

    email = user_data.get("email")
    password = user_data.get("password")

    errors = []
    if not email or (isinstance(email, str) and not email.strip()):
        errors.append("email is required")
    if not password or (isinstance(password, str) and not password.strip()):
        errors.append("password is required")

    if errors:
        raise HTTPException(status_code=422, detail=errors)

    user = db.find_user_by_email(email.strip())
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_token(user.id)
    return _user_response(user, token)


@router.get("/api/user")
def get_current(user: UserRecord = Depends(get_current_user)):
    token = create_token(user.id)
    return _user_response(user, token)


@router.put("/api/user")
def update_user(body: dict, user: UserRecord = Depends(get_current_user)):
    user_data = body.get("user")
    if not user_data:
        raise HTTPException(status_code=422, detail="Missing user data")

    updates = {}

    if "username" in user_data:
        username = user_data["username"]
        if not username or (isinstance(username, str) and not username.strip()):
            raise HTTPException(status_code=422, detail="username cannot be empty")
        username = username.strip()
        # Check uniqueness only if changing to a different username
        if username.lower() != user.username.lower():
            if db.find_user_by_username(username):
                raise HTTPException(status_code=409, detail="username already taken")
        updates["username"] = username

    if "email" in user_data:
        email = user_data["email"]
        if not email or (isinstance(email, str) and not email.strip()):
            raise HTTPException(status_code=422, detail="email cannot be empty")
        email = email.strip()
        # Check uniqueness only if changing to a different email
        if email.lower() != user.email.lower():
            if db.find_user_by_email(email):
                raise HTTPException(status_code=409, detail="email already taken")
        updates["email"] = email.lower()

    if "password" in user_data:
        password = user_data["password"]
        if password:
            updates["password_hash"] = hash_password(password)

    if "bio" in user_data:
        bio = user_data["bio"]
        # Empty string → null
        updates["bio"] = None if (isinstance(bio, str) and not bio.strip()) or bio is None else bio

    if "image" in user_data:
        image = user_data["image"]
        # Empty string → null
        updates["image"] = None if (isinstance(image, str) and not image.strip()) or image is None else image

    if updates:
        db.update_user(user.id, **updates)

    token = create_token(user.id)
    return _user_response(user, token)
