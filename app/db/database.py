"""In-memory database for the blogging platform."""

from __future__ import annotations

import re
import threading
from datetime import datetime, timezone
from dataclasses import dataclass, field


@dataclass
class UserRecord:
    id: int
    username: str
    email: str  # stored lowercase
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
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class CommentRecord:
    id: int
    body: str
    article_id: int
    author_id: int
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class Database:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.users: dict[int, UserRecord] = {}
        self.articles: dict[int, ArticleRecord] = {}
        self.comments: dict[int, CommentRecord] = {}
        self.favorites: set[tuple[int, int]] = set()  # (user_id, article_id)
        self.follows: set[tuple[int, int]] = set()  # (follower_id, followed_id)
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
            user = UserRecord(
                id=self._user_seq,
                username=username,
                email=email.lower(),
                password_hash=password_hash,
            )
            self.users[user.id] = user
            return user

    def find_user_by_email(self, email: str) -> UserRecord | None:
        email_lower = email.lower()
        for u in self.users.values():
            if u.email == email_lower:
                return u
        return None

    def find_user_by_username(self, username: str) -> UserRecord | None:
        username_lower = username.lower()
        for u in self.users.values():
            if u.username.lower() == username_lower:
                return u
        return None

    def find_user_by_id(self, user_id: int) -> UserRecord | None:
        return self.users.get(user_id)

    def update_user(self, user_id: int, **kwargs) -> UserRecord | None:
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
        slug = title.lower().strip()
        slug = re.sub(r"[^a-z0-9\s-]", "", slug)
        slug = re.sub(r"[\s-]+", "-", slug).strip("-")
        return slug if slug else "untitled"

    def _generate_unique_slug(self, title: str) -> str:
        base = self._slugify(title)
        if base not in self._slug_counts:
            self._slug_counts[base] = 1
            return base
        self._slug_counts[base] += 1
        return f"{base}-{self._slug_counts[base]}"

    # ── Articles ──

    def add_article(
        self,
        title: str,
        description: str,
        body: str,
        tag_list: list[str],
        author_id: int,
    ) -> ArticleRecord:
        with self._lock:
            slug = self._generate_unique_slug(title)
            now = datetime.now(timezone.utc)
            self._article_seq += 1
            article = ArticleRecord(
                id=self._article_seq,
                slug=slug,
                title=title,
                description=description,
                body=body,
                tag_list=tag_list,
                author_id=author_id,
                created_at=now,
                updated_at=now,
            )
            self.articles[article.id] = article
            return article

    def find_article_by_slug(self, slug: str) -> ArticleRecord | None:
        for a in self.articles.values():
            if a.slug == slug:
                return a
        return None

    def update_article(self, article_id: int, **kwargs) -> ArticleRecord | None:
        with self._lock:
            article = self.articles.get(article_id)
            if not article:
                return None
            for key, value in kwargs.items():
                setattr(article, key, value)
            article.updated_at = datetime.now(timezone.utc)
            return article

    def delete_article(self, article_id: int) -> None:
        with self._lock:
            self.articles.pop(article_id, None)
            # Remove associated comments
            to_remove = [cid for cid, c in self.comments.items() if c.article_id == article_id]
            for cid in to_remove:
                del self.comments[cid]
            # Remove associated favorites
            self.favorites = {(uid, aid) for uid, aid in self.favorites if aid != article_id}

    def list_articles(
        self,
        *,
        tag: str | None = None,
        author: str | None = None,
        favorited: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[ArticleRecord], int]:
        filtered = list(self.articles.values())

        if tag:
            filtered = [a for a in filtered if tag in a.tag_list]

        if author:
            author_user = self.find_user_by_username(author)
            if author_user:
                filtered = [a for a in filtered if a.author_id == author_user.id]
            else:
                filtered = []

        if favorited:
            fav_user = self.find_user_by_username(favorited)
            if fav_user:
                fav_article_ids = {aid for uid, aid in self.favorites if uid == fav_user.id}
                filtered = [a for a in filtered if a.id in fav_article_ids]
            else:
                filtered = []

        filtered.sort(key=lambda a: a.created_at, reverse=True)
        total = len(filtered)
        page = filtered[offset : offset + limit]
        return page, total

    def get_feed_articles(
        self,
        user_id: int,
        *,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[ArticleRecord], int]:
        followed_ids = {fid for uid, fid in self.follows if uid == user_id}
        filtered = [a for a in self.articles.values() if a.author_id in followed_ids]
        filtered.sort(key=lambda a: a.created_at, reverse=True)
        total = len(filtered)
        page = filtered[offset : offset + limit]
        return page, total

    def get_all_tags(self) -> list[str]:
        tags: set[str] = set()
        for a in self.articles.values():
            tags.update(a.tag_list)
        return sorted(tags)

    # ── Comments ──

    def add_comment(self, body: str, article_id: int, author_id: int) -> CommentRecord:
        with self._lock:
            self._comment_seq += 1
            now = datetime.now(timezone.utc)
            comment = CommentRecord(
                id=self._comment_seq,
                body=body,
                article_id=article_id,
                author_id=author_id,
                created_at=now,
                updated_at=now,
            )
            self.comments[comment.id] = comment
            return comment

    def find_comment_by_id(self, comment_id: int) -> CommentRecord | None:
        return self.comments.get(comment_id)

    def list_comments_for_article(self, article_id: int) -> list[CommentRecord]:
        comments = [c for c in self.comments.values() if c.article_id == article_id]
        comments.sort(key=lambda c: c.created_at, reverse=True)
        return comments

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


# Singleton
db = Database()
