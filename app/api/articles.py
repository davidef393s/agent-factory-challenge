"""Article endpoints: create, list, get, update, delete, feed, favorites."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Response

from app.db.database import ArticleRecord, UserRecord, db
from app.services.dependencies import get_current_user, get_optional_user

router = APIRouter()


def _author_profile(user: UserRecord, *, current_user: UserRecord | None = None) -> dict:
    following = bool(current_user and db.is_following(current_user.id, user.id))
    return {"username": user.username, "bio": user.bio, "image": user.image, "following": following}


def _article_dict(article: ArticleRecord, *, include_body: bool = True, current_user: UserRecord | None = None) -> dict:
    author = db.find_user_by_id(article.author_id)
    favorited = bool(current_user and db.is_favorited(current_user.id, article.id))
    data: dict = {
        "slug": article.slug,
        "title": article.title,
        "description": article.description,
        "tagList": article.tag_list,
        "createdAt": article.created_at.isoformat().replace("+00:00", "Z"),
        "updatedAt": article.updated_at.isoformat().replace("+00:00", "Z"),
        "favorited": favorited,
        "favoritesCount": db.favorites_count(article.id),
        "author": _author_profile(author, current_user=current_user) if author else {},
    }
    if include_body:
        data["body"] = article.body
    return data


def _get_article_or_404(slug: str) -> ArticleRecord:
    article = db.find_article_by_slug(slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article


def _require_author(article: ArticleRecord, user: UserRecord) -> None:
    if article.author_id != user.id:
        raise HTTPException(status_code=403, detail="Not the author")


def _validate_pagination(limit: int, offset: int) -> None:
    if limit < 0 or offset < 0:
        raise HTTPException(status_code=422, detail="limit and offset must be non-negative")


# ── Feed ──

@router.get("/api/articles/feed")
def feed_articles(
    limit: int = Query(20),
    offset: int = Query(0),
    current_user: UserRecord = Depends(get_current_user),
) -> dict:
    _validate_pagination(limit, offset)
    articles, total = db.get_feed_articles(current_user.id, limit=limit, offset=offset)
    return {
        "articles": [_article_dict(a, include_body=False, current_user=current_user) for a in articles],
        "articlesCount": total,
    }


# ── CRUD ──

def _dedupe_tags(tag_list: list[str]) -> list[str]:
    seen: set[str] = set()
    return [tag for tag in tag_list if tag not in seen and not seen.add(tag)]  # type: ignore[func-returns-value]


def _is_blank(value: object) -> bool:
    return not value or (isinstance(value, str) and not value.strip())


def _validate_article_fields(data: dict) -> tuple[str, str, str]:
    errors = [f"{f} is required" for f in ("title", "description", "body") if _is_blank(data.get(f))]
    if errors:
        raise HTTPException(status_code=422, detail=errors)
    return data["title"], data["description"], data["body"]


@router.post("/api/articles", status_code=201)
def create_article(body: dict, user: UserRecord = Depends(get_current_user)) -> dict:
    article_data = body.get("article")
    if not article_data:
        raise HTTPException(status_code=422, detail="Missing article data")

    title, description, article_body = _validate_article_fields(article_data)
    article = db.add_article(
        title=title, description=description, body=article_body,
        tag_list=_dedupe_tags(article_data.get("tagList", [])), author_id=user.id,
    )
    return {"article": _article_dict(article, current_user=user)}


@router.get("/api/articles")
def list_articles(
    tag: str | None = Query(None),
    author: str | None = Query(None),
    favorited: str | None = Query(None),
    limit: int = Query(20),
    offset: int = Query(0),
    current_user: UserRecord | None = Depends(get_optional_user),
) -> dict:
    _validate_pagination(limit, offset)
    articles, total = db.list_articles(tag=tag, author=author, favorited=favorited, limit=limit, offset=offset)
    return {
        "articles": [_article_dict(a, include_body=False, current_user=current_user) for a in articles],
        "articlesCount": total,
    }


@router.get("/api/articles/{slug}")
def get_article(slug: str, current_user: UserRecord | None = Depends(get_optional_user)) -> dict:
    return {"article": _article_dict(_get_article_or_404(slug), current_user=current_user)}


@router.put("/api/articles/{slug}")
def update_article(slug: str, body: dict, current_user: UserRecord = Depends(get_current_user)) -> dict:
    article = _get_article_or_404(slug)
    _require_author(article, current_user)

    article_data = body.get("article")
    if not article_data:
        raise HTTPException(status_code=422, detail="Missing article data")

    updates: dict[str, str] = {}
    for field in ("title", "description", "body"):
        if field in article_data:
            updates[field] = article_data[field]

    if updates:
        db.update_article(article.id, **updates)

    return {"article": _article_dict(article, current_user=current_user)}


@router.delete("/api/articles/{slug}")
def delete_article(slug: str, current_user: UserRecord = Depends(get_current_user)) -> Response:
    article = _get_article_or_404(slug)
    _require_author(article, current_user)
    db.delete_article(article.id)
    return Response(status_code=204)


# ── Favorites ──

@router.post("/api/articles/{slug}/favorite")
def favorite_article(slug: str, current_user: UserRecord = Depends(get_current_user)) -> dict:
    article = _get_article_or_404(slug)
    db.add_favorite(current_user.id, article.id)
    return {"article": _article_dict(article, current_user=current_user)}


@router.delete("/api/articles/{slug}/favorite")
def unfavorite_article(slug: str, current_user: UserRecord = Depends(get_current_user)) -> dict:
    article = _get_article_or_404(slug)
    db.remove_favorite(current_user.id, article.id)
    return {"article": _article_dict(article, current_user=current_user)}
