"""Article endpoints: create, list, get by slug."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query

from app.db.database import ArticleRecord, UserRecord, db
from app.services.auth import create_token
from app.services.dependencies import get_current_user

router = APIRouter()


def _author_profile(user: UserRecord) -> dict:
    return {
        "username": user.username,
        "bio": user.bio,
        "image": user.image,
    }


def _article_response(article: ArticleRecord, *, include_body: bool = True) -> dict:
    author = db.find_user_by_id(article.author_id)
    data: dict = {
        "slug": article.slug,
        "title": article.title,
        "description": article.description,
        "tagList": article.tag_list,
        "createdAt": article.created_at.isoformat().replace("+00:00", "Z"),
        "updatedAt": article.updated_at.isoformat().replace("+00:00", "Z"),
        "author": _author_profile(author) if author else {},
    }
    if include_body:
        data["body"] = article.body
    return data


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
    # Deduplicate tags preserving order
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
    return {"article": _article_response(article)}


@router.get("/api/articles")
def list_articles(
    tag: str | None = Query(None),
    author: str | None = Query(None),
    limit: int = Query(20),
    offset: int = Query(0),
):
    if limit < 0 or offset < 0:
        raise HTTPException(status_code=422, detail="limit and offset must be non-negative")

    articles, total = db.list_articles(tag=tag, author=author, limit=limit, offset=offset)
    return {
        "articles": [_article_response(a, include_body=False) for a in articles],
        "articlesCount": total,
    }


@router.get("/api/articles/{slug}")
def get_article(slug: str):
    article = db.find_article_by_slug(slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return {"article": _article_response(article)}
