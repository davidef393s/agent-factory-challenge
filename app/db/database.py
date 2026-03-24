"""In-memory database for the blogging platform."""

from __future__ import annotations

import re
import threading
from dataclasses import dataclass, field
from datetime import UTC, datetime


@dataclass
class UserRecord:
    id: int
    username: str
    email: str
    password_hash: str
    bio: str | None = None
    image: str | None = None


@dataclass
class ArticleRecord:
    id: int
    slug: str
    title: str
    description: str
    body: str
    tag_list: list[str] = field(default_factory=list)
    author_id: int = 0
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass
class CommentRecord:
    id: int
    body: str
    article_id: int
    author_id: int
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))


class Database:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.users: dict[int, UserRecord] = {}
        self.articles: dict[int, ArticleRecord] = {}
        self.comments: dict[int, CommentRecord] = {}
        self.favorites: set[tuple[int, int]] = set()
        self.follows: set[tuple[int, int]] = set()
        self._user_seq = 0
        self._article_seq = 0
        self._comment_seq = 0
        self._slug_counts: dict[str, int] = {}

    def reset(self) -> None:
        with self._lock:
            self.users.clear()
            self.articles.clear()
            self.comments.clear()
            self.favorites.clear()
            self.follows.clear()
            self._user_seq = 0
            self._article_seq = 0
            self._comment_seq = 0
            self._slug_counts.clear()

    # ── Users ──

    def add_user(self, username: str, email: str, password_hash: str) -> UserRecord:
        with self._lock:
            self._user_seq += 1
            user = UserRecord(id=self._user_seq, username=username, email=email.lower(), password_hash=password_hash)
            self.users[user.id] = user
            return user

    def find_user_by_email(self, email: str) -> UserRecord | None:
        lower = email.lower()
        return next((u for u in self.users.values() if u.email == lower), None)

    def find_user_by_username(self, username: str) -> UserRecord | None:
        lower = username.lower()
        return next((u for u in self.users.values() if u.username.lower() == lower), None)

    def find_user_by_id(self, user_id: int) -> UserRecord | None:
        return self.users.get(user_id)

    def update_user(self, user_id: int, **kwargs: str | None) -> UserRecord | None:
        with self._lock:
            user = self.users.get(user_id)
            if not user:
                return None
            for key, value in kwargs.items():
                setattr(user, key, value)
            return user

    # ── Slugs ──

    @staticmethod
    def _slugify(title: str) -> str:
        slug = re.sub(r"[^a-z0-9\s-]", "", title.lower().strip())
        slug = re.sub(r"[\s-]+", "-", slug).strip("-")
        return slug or "untitled"

    def _unique_slug(self, title: str) -> str:
        base = self._slugify(title)
        if base not in self._slug_counts:
            self._slug_counts[base] = 1
            return base
        self._slug_counts[base] += 1
        return f"{base}-{self._slug_counts[base]}"

    # ── Articles ──

    def add_article(
        self, *, title: str, description: str, body: str, tag_list: list[str], author_id: int,
    ) -> ArticleRecord:
        with self._lock:
            now = datetime.now(UTC)
            self._article_seq += 1
            article = ArticleRecord(
                id=self._article_seq, slug=self._unique_slug(title),
                title=title, description=description, body=body,
                tag_list=tag_list, author_id=author_id, created_at=now, updated_at=now,
            )
            self.articles[article.id] = article
            return article

    def find_article_by_slug(self, slug: str) -> ArticleRecord | None:
        return next((a for a in self.articles.values() if a.slug == slug), None)

    def update_article(self, article_id: int, **kwargs: str) -> ArticleRecord | None:
        with self._lock:
            article = self.articles.get(article_id)
            if not article:
                return None
            for key, value in kwargs.items():
                setattr(article, key, value)
            article.updated_at = datetime.now(UTC)
            return article

    def delete_article(self, article_id: int) -> None:
        with self._lock:
            self.articles.pop(article_id, None)
            to_remove = [cid for cid, c in self.comments.items() if c.article_id == article_id]
            for cid in to_remove:
                del self.comments[cid]
            self.favorites = {(uid, aid) for uid, aid in self.favorites if aid != article_id}

    def _filter_by_tag(self, articles: list[ArticleRecord], tag: str) -> list[ArticleRecord]:
        return [a for a in articles if tag in a.tag_list]

    def _filter_by_author(self, articles: list[ArticleRecord], author: str) -> list[ArticleRecord]:
        user = self.find_user_by_username(author)
        return [a for a in articles if a.author_id == user.id] if user else []

    def _filter_by_favorited(self, articles: list[ArticleRecord], username: str) -> list[ArticleRecord]:
        user = self.find_user_by_username(username)
        if not user:
            return []
        fav_ids = {aid for uid, aid in self.favorites if uid == user.id}
        return [a for a in articles if a.id in fav_ids]

    def list_articles(
        self, *, tag: str | None = None, author: str | None = None,
        favorited: str | None = None, limit: int = 20, offset: int = 0,
    ) -> tuple[list[ArticleRecord], int]:
        result = list(self.articles.values())
        if tag:
            result = self._filter_by_tag(result, tag)
        if author:
            result = self._filter_by_author(result, author)
        if favorited:
            result = self._filter_by_favorited(result, favorited)
        result.sort(key=lambda a: a.created_at, reverse=True)
        return result[offset: offset + limit], len(result)

    def get_feed_articles(self, user_id: int, *, limit: int = 20, offset: int = 0) -> tuple[list[ArticleRecord], int]:
        followed_ids = {fid for uid, fid in self.follows if uid == user_id}
        filtered = sorted(
            (a for a in self.articles.values() if a.author_id in followed_ids),
            key=lambda a: a.created_at, reverse=True,
        )
        return filtered[offset: offset + limit], len(filtered)

    def get_all_tags(self) -> list[str]:
        tags: set[str] = set()
        for a in self.articles.values():
            tags.update(a.tag_list)
        return sorted(tags)

    # ── Comments ──

    def add_comment(self, *, body: str, article_id: int, author_id: int) -> CommentRecord:
        with self._lock:
            self._comment_seq += 1
            now = datetime.now(UTC)
            comment = CommentRecord(
                id=self._comment_seq, body=body, article_id=article_id,
                author_id=author_id, created_at=now, updated_at=now,
            )
            self.comments[comment.id] = comment
            return comment

    def find_comment_by_id(self, comment_id: int) -> CommentRecord | None:
        return self.comments.get(comment_id)

    def list_comments_for_article(self, article_id: int) -> list[CommentRecord]:
        return sorted(
            (c for c in self.comments.values() if c.article_id == article_id),
            key=lambda c: c.created_at, reverse=True,
        )

    def delete_comment(self, comment_id: int) -> None:
        with self._lock:
            self.comments.pop(comment_id, None)

    # ── Favorites ──

    def add_favorite(self, user_id: int, article_id: int) -> None:
        with self._lock:
            self.favorites.add((user_id, article_id))

    def remove_favorite(self, user_id: int, article_id: int) -> None:
        with self._lock:
            self.favorites.discard((user_id, article_id))

    def is_favorited(self, user_id: int, article_id: int) -> bool:
        return (user_id, article_id) in self.favorites

    def favorites_count(self, article_id: int) -> int:
        return sum(1 for _, aid in self.favorites if aid == article_id)

    # ── Follows ──

    def add_follow(self, follower_id: int, followed_id: int) -> None:
        with self._lock:
            self.follows.add((follower_id, followed_id))

    def remove_follow(self, follower_id: int, followed_id: int) -> None:
        with self._lock:
            self.follows.discard((follower_id, followed_id))

    def is_following(self, follower_id: int, followed_id: int) -> bool:
        return (follower_id, followed_id) in self.follows


db = Database()
