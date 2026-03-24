"""Pydantic models per Wave 2 — Comments, Favorites, Follow, Feed, Update Article/User.

Contratto di interfaccia PARZIALE. I modelli di response per feed e
update articoli seguono i pattern esistenti di Wave 1 — vedi REQUIREMENTS.md.
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

# ─── Comments ─────────────────────────────────────────────────────────

class CommentCreate(BaseModel):
    """POST /api/articles/:slug/comments — request body (dentro envelope {"comment": ...})"""
    body: str


class Comment(BaseModel):
    """Rappresentazione completa di un commento.

    Il campo `author` contiene il profilo pubblico dell'autore del commento,
    con la stessa struttura usata negli articoli — vedi REQUIREMENTS.md.
    """
    id: int
    createdAt: datetime
    updatedAt: datetime
    body: str
    author: dict


class CommentResponse(BaseModel):
    """Envelope: {"comment": {...}}"""
    comment: Comment


class CommentsResponse(BaseModel):
    """Envelope: {"comments": [...]}"""
    comments: list[Comment]


# ─── Profile response ────────────────────────────────────────────────

class ProfileResponse(BaseModel):
    """Envelope: {"profile": {...}}

    Il profilo include username, bio, immagine e il campo `following`
    che indica se l'utente autenticato segue questo profilo.
    """
    profile: dict


# ─── User update ─────────────────────────────────────────────────────

class UserUpdate(BaseModel):
    """PUT /api/user — request body (dentro envelope {"user": ...})

    Tutti i campi sono opzionali. Solo i campi presenti vengono aggiornati.
    email/username vuoti o null → 422.
    bio/image vuoti → normalizzati a null.
    """
    email: str | None = None
    username: str | None = None
    password: str | None = None
    bio: str | None = None
    image: str | None = None

