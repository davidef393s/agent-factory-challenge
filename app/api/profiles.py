"""Profile endpoints: get profile, follow, unfollow."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.db.database import UserRecord, db
from app.services.dependencies import get_current_user, get_optional_user

router = APIRouter()


def _profile_dict(user: UserRecord, *, current_user: UserRecord | None = None) -> dict:
    following = bool(current_user and db.is_following(current_user.id, user.id))
    return {"username": user.username, "bio": user.bio, "image": user.image, "following": following}


def _get_user_or_404(username: str) -> UserRecord:
    user = db.find_user_by_username(username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/api/profiles/{username}")
def get_profile(username: str, current_user: UserRecord | None = Depends(get_optional_user)) -> dict:
    return {"profile": _profile_dict(_get_user_or_404(username), current_user=current_user)}


@router.post("/api/profiles/{username}/follow")
def follow_user(username: str, current_user: UserRecord = Depends(get_current_user)) -> dict:
    user = _get_user_or_404(username)
    if user.id == current_user.id:
        raise HTTPException(status_code=422, detail="Cannot follow yourself")
    db.add_follow(current_user.id, user.id)
    return {"profile": _profile_dict(user, current_user=current_user)}


@router.delete("/api/profiles/{username}/follow")
def unfollow_user(username: str, current_user: UserRecord = Depends(get_current_user)) -> dict:
    user = _get_user_or_404(username)
    db.remove_follow(current_user.id, user.id)
    return {"profile": _profile_dict(user, current_user=current_user)}
