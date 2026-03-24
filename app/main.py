"""FastAPI application entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

from fastapi import FastAPI, HTTPException, Request

if TYPE_CHECKING:
    from collections.abc import AsyncIterator
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.articles import router as articles_router
from app.api.comments import router as comments_router
from app.api.profiles import router as profiles_router
from app.api.tags import router as tags_router
from app.api.users import router as users_router
from app.db.database import db


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    db.reset()
    yield


app = FastAPI(title="Agent Factory", version="0.1.0", lifespan=lifespan)


@app.exception_handler(HTTPException)
async def http_exception_handler(_request: Request, exc: HTTPException) -> JSONResponse:
    messages = exc.detail if isinstance(exc.detail, list) else [str(exc.detail)]
    return JSONResponse(status_code=exc.status_code, content={"errors": {"body": messages}})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request: Request, exc: RequestValidationError) -> JSONResponse:
    messages = []
    for error in exc.errors():
        loc = " -> ".join(str(part) for part in error["loc"] if part != "body")
        messages.append(f"{loc}: {error['msg']}" if loc else error["msg"])
    return JSONResponse(status_code=422, content={"errors": {"body": messages or ["Validation error"]}})


app.include_router(users_router)
app.include_router(articles_router)
app.include_router(tags_router)
app.include_router(profiles_router)
app.include_router(comments_router)


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/ping")
async def ping() -> dict[str, str]:
    return {"ping": "pong"}
