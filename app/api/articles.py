"""Article endpoints: create, list, get, update, delete, feed, favorites."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query

from app.db.database import ArticleRecord, UserRecord, db
from app.services.dependencies import get_current_user, get_optional_user

router = APIRouter()


def _author_profile(user: UserRecord, *, current_user: UserRecord | None = None) -> dict:
    following = False
    if current_user and user:
        following = db.is_following(current_user.id, user.id)
    return {
        "username": user.username,
        "bio": user.bio,
        "image": user.image,
        "following": following,
    }


def _article_response(
    article: ArticleRecord,
    *,
    include_body: bool = True,
    current_user: UserRecord | None = None,
) -> dict:
    author = db.find_user_by_id(article.author_id)
    favorited = False
    if current_user:
        favorited = db.is_favorited(current_user.id, article.id)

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


# ── Feed (must be before /:slug to avoid route conflict) ──

@router.get("/api/articles/feed")
def feed_articles(
    limit: int = Query(20),
    offset: int = Query(0),
    current_user: UserRecord = Depends(get_current_user),
):
    if limit < 0 or offset < 0:
        raise HTTPException(status_code=422, detail="limit and offset must be non-negative")

    articles, total = db.get_feed_articles(current_user.id, limit=limit, offset=offset)
    return {
        "articles": [_article_response(a, include_body=False, current_user=current_user) for a in articles],
        "articlesCount": total,
    }


# ── CRUD ──

@router.post("/api/articles", status_code=201)
def create_article(body: dict, user: UserRecord = Depends(get_current_user)):
    article_data = body.get("article")
    if not article_data:
        raise HTTPException(status_code=422, detail="Missing article data")

    title = article_data.get("title")
    description = article_data.get("description")
    article_body = article_data.get("body")

    errors = []
    if not title or (isinstance(title, str) and not title.strip()):
        errors.append("title is required")
    if not description or (isinstance(description, str) and not description.strip()):
        errors.append("description is required")
    if not article_body or (isinstance(article_body, str) and not article_body.strip()):
        errors.append("body is required")

    if errors:
        raise HTTPException(status_code=422, detail=errors)

    tag_list = article_data.get("tagList", [])
    seen: set[str] = set()
    unique_tags: list[str] = []
    for tag in tag_list:
        if tag not in seen:
            seen.add(tag)
            unique_tags.append(tag)

    article = db.add_article(
        title=title,
        description=description,
        body=article_body,
        tag_list=unique_tags,
        author_id=user.id,
    )
    return {"article": _article_response(article, current_user=user)}


@router.get("/api/articles")
def list_articles(
    tag: str | None = Query(None),
    author: str | None = Query(None),
    favorited: str | None = Query(None),
    limit: int = Query(20),
    offset: int = Query(0),
    current_user: UserRecord | None = Depends(get_optional_user),
):
    if limit < 0 or offset < 0:
        raise HTTPException(status_code=422, detail="limit and offset must be non-negative")

    articles, total = db.list_articles(tag=tag, author=author, favorited=favorited, limit=limit, offset=offset)
    return {
        "articles": [_article_response(a, include_body=False, current_user=current_user) for a in articles],
        "articlesCount": total,
    }


@router.get("/api/articles/{slug}")
def get_article(slug: str, current_user: UserRecord | None = Depends(get_optional_user)):
    article = db.find_article_by_slug(slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return {"article": _article_response(article, current_user=current_user)}


@router.put("/api/articles/{slug}")
def update_article(slug: str, body: dict, current_user: UserRecord = Depends(get_current_user)):
    article = db.find_article_by_slug(slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    if article.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not the author")

    article_data = body.get("article")
    if not article_data:
        raise HTTPException(status_code=422, detail="Missing article data")

    updates = {}
    if "title" in article_data:
        title = article_data["title"]
        if not title or (isinstance(title, str) and not title.strip()):
            raise HTTPException(status_code=422, detail="title cannot be empty")
        updates["title"] = title
    if "description" in article_data:
        desc = article_data["description"]
        if not desc or (isinstance(desc, str) and not desc.strip()):
            raise HTTPException(status_code=422, detail="description cannot be empty")
        updates["description"] = desc
    if "body" in article_data:
        b = article_data["body"]
        if not b or (isinstance(b, str) and not b.strip()):
            raise HTTPException(status_code=422, detail="body cannot be empty")
        updates["body"] = b

    if updates:
        db.update_article(article.id, **updates)

    return {"article": _article_response(article, current_user=current_user)}


@router.delete("/api/articles/{slug}", status_code=204)
def delete_article(slug: str, current_user: UserRecord = Depends(get_current_user)):
    article = db.find_article_by_slug(slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    if article.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not the author")
    db.delete_article(article.id)
    return None


# ── Favorites ──

@router.post("/api/articles/{slug}/favorite")
def favorite_article(slug: str, current_user: UserRecord = Depends(get_current_user)):
    article = db.find_article_by_slug(slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    db.add_favorite(current_user.id, article.id)
    return {"article": _article_response(article, current_user=current_user)}


@router.delete("/api/articles/{slug}/favorite")
def unfavorite_article(slug: str, current_user: UserRecord = Depends(get_current_user)):
    article = db.find_article_by_slug(slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    db.remove_favorite(current_user.id, article.id)
    return {"article": _article_response(article, current_user=current_user)}
