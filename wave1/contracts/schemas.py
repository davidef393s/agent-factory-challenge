"""Pydantic models per Wave 1 — Auth + Articles CRUD.

Contratto di interfaccia: i modelli definiti qui rappresentano l'API pubblica.
Le response dei partecipanti DEVONO matchare questi schema esattamente.

"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

# ─── Errors ───────────────────────────────────────────────────────────

class ErrorsBody(BaseModel):
    """Corpo degli errori: {"errors": {"field": ["message", ...]}}"""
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


# ─── Profile (author embed) ──────────────────────────────────────────

class Profile(BaseModel):
    """Profilo pubblico, usato come `author` negli articoli."""
    username: str
    bio: str | None = None
    image: str | None = None
    following: bool = False


# ─── Article ──────────────────────────────────────────────────────────

class ArticleCreate(BaseModel):
    """POST /api/articles — request body (dentro envelope {"article": ...})"""
    title: str
    description: str
    body: str
    tagList: list[str] = Field(default_factory=list)


class Article(BaseModel):
    """Rappresentazione completa di un articolo (single article response)."""
    slug: str
    title: str
    description: str
    body: str
    tagList: list[str] = Field(default_factory=list)
    createdAt: datetime
    updatedAt: datetime
    favorited: bool = False
    favoritesCount: int = 0
    author: Profile


class ArticleSummary(BaseModel):
    """Articolo in lista — come Article ma SENZA body."""
    slug: str
    title: str
    description: str
    tagList: list[str] = Field(default_factory=list)
    createdAt: datetime
    updatedAt: datetime
    favorited: bool = False
    favoritesCount: int = 0
    author: Profile


class ArticleResponse(BaseModel):
    """Envelope: {"article": {...}}"""
    article: Article


class ArticlesResponse(BaseModel):
    """Envelope: {"articles": [...], "articlesCount": N}"""
    articles: list[ArticleSummary]
    articlesCount: int


# ─── Tags ─────────────────────────────────────────────────────────────

class TagsResponse(BaseModel):
    """GET /api/tags — {"tags": ["tag1", "tag2", ...]}"""
    tags: list[str]
