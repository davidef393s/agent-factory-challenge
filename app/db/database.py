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


class Database:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.users: dict[int, UserRecord] = {}
        self.articles: dict[int, ArticleRecord] = {}
        self._user_seq = 0
        self._article_seq = 0
        self._slug_counts: dict[str, int] = {}

    def reset(self) -> None:
        with self._lock:
            self.users.clear()
            self.articles.clear()
            self._user_seq = 0
            self._article_seq = 0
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

    # ── Slugs ──

    @staticmethod
    def _slugify(title: str) -> str:
        slug = title.lower().strip()
        slug = re.sub(r"[^a-z0-9\s-]", "", slug)
        slug = re.sub(r"[\s-]+", "-", slug).strip("-")
        return slug if slug else "untitled"

    def _generate_unique_slug(self, title: str) -> str:
        base = self._slugify(title)
        # Check if base slug exists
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

    def list_articles(
        self,
        *,
        tag: str | None = None,
        author: str | None = None,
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

        # Sort by created_at descending
        filtered.sort(key=lambda a: a.created_at, reverse=True)
        total = len(filtered)
        page = filtered[offset : offset + limit]
        return page, total

    def get_all_tags(self) -> list[str]:
        tags: set[str] = set()
        for a in self.articles.values():
            tags.update(a.tag_list)
        return sorted(tags)


# Singleton
db = Database()
