"""Pydantic models per Wave 1 — Auth + Articles CRUD.

Contratto di interfaccia PARZIALE: definisce il formato delle envelope
e i modelli request. I modelli response degli articoli seguono la
struttura descritta in REQUIREMENTS.md — i campi esatti sono
responsabilità dell'implementazione.

"""

from __future__ import annotations

from pydantic import BaseModel, Field

# ─── Errors ───────────────────────────────────────────────────────────

class ErrorsBody(BaseModel):
    """Corpo degli errori: {"errors": {"body": ["message", ...]}}"""
    errors: dict[str, list[str]]


# ─── User ─────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    """POST /api/users — request body (dentro envelope {"user": ...})"""
    username: str
    email: str
    password: str


class UserLogin(BaseModel):
    """POST /api/users/login — request body (dentro envelope {"user": ...})"""
    email: str
    password: str


class User(BaseModel):
    """Rappresentazione pubblica di un utente (mai la password)."""
    email: str
    token: str
    username: str
    bio: str | None = None
    image: str | None = None


class UserResponse(BaseModel):
    """Envelope: {"user": {...}}"""
    user: User


# ─── Article (request only) ──────────────────────────────────────────

class ArticleCreate(BaseModel):
    """POST /api/articles — request body (dentro envelope {"article": ...})"""
    title: str
    description: str
    body: str
    tagList: list[str] = Field(default_factory=list)


# ─── Tags ─────────────────────────────────────────────────────────────

class TagsResponse(BaseModel):
    """GET /api/tags — {"tags": ["tag1", "tag2", ...]}"""
    tags: list[str]
