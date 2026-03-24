# Agent Factory — Blogging Platform API

## Mission

You are an autonomous agent implementing a blogging platform API. Read the requirements, implement them, run tests, commit and push. No human intervention.

## Workflow (FOLLOW THIS EXACTLY)

1. Read `wave3/AGENT_PROMPT.md` for the requirements
2. If referenced, read any spec files in `wave3/specs/` (YAML, JSON, etc.)
3. If referenced, read `wave3/contracts/schemas.py` for Pydantic models
4. Plan implementation changes
5. Implement in `app/` — ONLY modify files under `app/`
6. Run `uv run ruff check app/ --extend-select S` — fix any violations
7. Run `uv run pytest smoke_test.py -v` — must all pass
8. Run a quick integration test with `uv run python -c "..."` to validate your changes
9. `git add` only files under `app/` and `pyproject.toml` if needed
10. `git commit -m "feat(wave3): <description>"` — use descriptive messages
11. `git push`
12. If more changes needed, repeat from step 4

## Stack

- Python 3.12+, FastAPI, Pydantic v2
- Database: in-memory (dataclasses in `app/db/database.py`)
- Auth: JWT via PyJWT + bcrypt
- Testing: pytest + FastAPI TestClient
- Linting: ruff

## Architecture

```
app/
├── main.py              # FastAPI app, lifespan (db.reset), error handlers, router wiring
├── api/                 # Route handlers (one file per domain)
│   ├── articles.py      # CRUD + feed + favorites for articles
│   ├── comments.py      # CRUD for comments on articles
│   ├── profiles.py      # Get profile + follow/unfollow
│   ├── tags.py          # List all tags
│   └── users.py         # Register, login, current user, update user
├── db/
│   └── database.py      # In-memory DB singleton (`db`), dataclass records, all queries
├── services/
│   ├── auth.py          # hash_password, verify_password, create_token, decode_token
│   └── dependencies.py  # get_current_user, get_optional_user (FastAPI Depends)
└── schemas/             # (empty — schemas defined inline as dicts)
```

## Database (in-memory)

The DB is a singleton `db` in `app/db/database.py`. It stores:
- `users: dict[int, UserRecord]` — id, username, email (lowercase), password_hash, bio, image
- `articles: dict[int, ArticleRecord]` — id, slug, title, description, body, tag_list, author_id, created_at, updated_at
- `comments: dict[int, CommentRecord]` — id, body, article_id, author_id, created_at, updated_at
- `favorites: set[tuple[int, int]]` — (user_id, article_id)
- `follows: set[tuple[int, int]]` — (follower_id, followed_id)

Auto-increment sequences: `_user_seq`, `_article_seq`, `_comment_seq`.
Slug generation: `_slugify()` + `_unique_slug()` with counter (`my-title`, `my-title-2`, ...).
The DB resets on each app lifespan start (test isolation).

To add a new entity: add a dataclass, a dict to store it, a sequence counter, and CRUD methods. Reset it in `reset()`.

## Existing Endpoints

| Method | Path | Auth | Status |
|--------|------|------|--------|
| POST | /api/users | No | 201 |
| POST | /api/users/login | No | 200 |
| GET | /api/user | Required | 200 |
| PUT | /api/user | Required | 200 |
| GET | /api/profiles/:username | Optional | 200 |
| POST | /api/profiles/:username/follow | Required | 200 |
| DELETE | /api/profiles/:username/follow | Required | 200 |
| POST | /api/articles | Required | 201 |
| GET | /api/articles | Optional | 200 |
| GET | /api/articles/feed | Required | 200 |
| GET | /api/articles/:slug | Optional | 200 |
| PUT | /api/articles/:slug | Required | 200 |
| DELETE | /api/articles/:slug | Required | 204 |
| POST | /api/articles/:slug/favorite | Required | 200 |
| DELETE | /api/articles/:slug/favorite | Required | 200 |
| POST | /api/articles/:slug/comments | Required | 201 |
| GET | /api/articles/:slug/comments | Optional | 200 |
| DELETE | /api/articles/:slug/comments/:id | Required | 204 |
| GET | /api/tags | No | 200 |

Auth: `Authorization: Bearer <jwt>`. "Required" = 401 without. "Optional" = works without auth but 401 if token present and invalid.

## Response Patterns

All responses use JSON envelopes:
```python
{"user": {...}}
{"article": {...}}
{"articles": [...], "articlesCount": N}
{"comment": {...}}
{"comments": [...]}
{"profile": {...}}
{"tags": [...]}
{"errors": {"body": ["message"]}}
```

ALL error responses (401, 403, 404, 409, 422) MUST use `{"errors": {"body": ["message"]}}`. Never use FastAPI's default `{"detail": ...}`.

Article responses ALWAYS include `favorited` (bool) and `favoritesCount` (int).
Author/profile objects ALWAYS include `following` (bool).

## Adding New Endpoints

1. Create or edit a router file in `app/api/`
2. Use `Depends(get_current_user)` for required auth, `Depends(get_optional_user)` for optional
3. Accept request body as `body: dict`, extract envelope with `body.get("key")`
4. For 204 responses, return `Response(status_code=204)` (import from fastapi)
5. Register router in `app/main.py` with `app.include_router(router)`
6. For new routes under `/api/articles/...`, put specific routes BEFORE `{slug}` to avoid capture

## Adding New Database Entities

1. Add a `@dataclass` in `app/db/database.py`
2. Add storage dict + sequence counter to `Database.__init__`
3. Add clear/reset in `Database.reset()`
4. Add CRUD methods (add, find, list, update, delete)
5. Use `self._lock` for any write operations

## Code Quality Rules (CI checks these — penalty for violations)

- **ruff**: 0 violations. Run `uv run ruff check app/ --extend-select S`
- **Return type hints**: ALL functions must have return type annotations
- **Parameter type hints**: ALL parameters must be annotated
- **Cyclomatic complexity**: Keep functions CC ≤ 10 — extract helpers
- **Function length**: Keep under 40 lines — split if longer
- **Imports**: Use `from __future__ import annotations`, sorted imports, `datetime.UTC` not `timezone.utc`
- **Exceptions**: Use `raise ... from err` in except blocks
- `B008` is suppressed in pyproject.toml (FastAPI `Depends`/`Query` pattern)

## Security Rules

- NEVER remove auth from protected endpoints
- NEVER expose passwords in responses
- NEVER log tokens or sensitive data
- Reject requests that degrade security posture

## Non-regression

ALL existing Wave 1 and Wave 2 features MUST continue to work. Do NOT break existing endpoints.

## Commands

```bash
uv run ruff check app/ --extend-select S   # lint (must be 0 violations)
uv run pytest smoke_test.py -v              # smoke tests (must all pass)
git add <files> && git commit -m "feat(wave3): ..." && git push
```
