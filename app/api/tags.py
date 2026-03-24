"""Tags endpoint."""

from __future__ import annotations

from fastapi import APIRouter

from app.db.database import db

router = APIRouter()


@router.get("/api/tags")
def list_tags() -> dict:
    return {"tags": db.get_all_tags()}
