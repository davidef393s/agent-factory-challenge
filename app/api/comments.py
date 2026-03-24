"""Comment endpoints: create, list, delete."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response

from app.db.database import CommentRecord, UserRecord, db
from app.services.dependencies import get_current_user, get_optional_user

router = APIRouter()


def _comment_dict(comment: CommentRecord, *, current_user: UserRecord | None = None) -> dict:
    author = db.find_user_by_id(comment.author_id)
    following = bool(current_user and author and db.is_following(current_user.id, author.id))
    return {
        "id": comment.id,
        "createdAt": comment.created_at.isoformat().replace("+00:00", "Z"),
        "updatedAt": comment.updated_at.isoformat().replace("+00:00", "Z"),
        "body": comment.body,
        "author": {
            "username": author.username if author else "",
            "bio": author.bio if author else None,
            "image": author.image if author else None,
            "following": following,
        },
    }


def _get_article_or_404(slug: str) -> int:
    """Return article ID or raise 404."""
    article = db.find_article_by_slug(slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article.id


@router.post("/api/articles/{slug}/comments", status_code=201)
def create_comment(slug: str, body: dict, current_user: UserRecord = Depends(get_current_user)) -> dict:
    article_id = _get_article_or_404(slug)
    comment_data = body.get("comment")
    if not comment_data:
        raise HTTPException(status_code=422, detail="Missing comment data")

    comment_body = comment_data.get("body")
    if not comment_body or (isinstance(comment_body, str) and not comment_body.strip()):
        raise HTTPException(status_code=422, detail="Comment body is required")

    comment = db.add_comment(body=comment_body, article_id=article_id, author_id=current_user.id)
    return {"comment": _comment_dict(comment, current_user=current_user)}


@router.get("/api/articles/{slug}/comments")
def list_comments(slug: str, current_user: UserRecord | None = Depends(get_optional_user)) -> dict:
    article_id = _get_article_or_404(slug)
    comments = db.list_comments_for_article(article_id)
    return {"comments": [_comment_dict(c, current_user=current_user) for c in comments]}


@router.delete("/api/articles/{slug}/comments/{comment_id}")
def delete_comment(slug: str, comment_id: int, current_user: UserRecord = Depends(get_current_user)) -> Response:
    article_id = _get_article_or_404(slug)
    comment = db.find_comment_by_id(comment_id)
    if not comment or comment.article_id != article_id:
        raise HTTPException(status_code=404, detail="Comment not found")
    if comment.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not the comment author")
    db.delete_comment(comment_id)
    return Response(status_code=204)
