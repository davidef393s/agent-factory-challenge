from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.db.database import db


@asynccontextmanager
async def lifespan(application: FastAPI):
    db.reset()
    yield


app = FastAPI(title="Agent Factory", version="0.1.0", lifespan=lifespan)


# ── Error handlers ──────────────────────────────────────────────────────

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Convert all HTTPExceptions to the {"errors": {"body": [...]}} envelope."""
    if isinstance(exc.detail, list):
        messages = exc.detail
    else:
        messages = [str(exc.detail)]
    return JSONResponse(
        status_code=exc.status_code,
        content={"errors": {"body": messages}},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Catch FastAPI's default 422 validation errors and reformat."""
    messages = []
    for error in exc.errors():
        loc = " -> ".join(str(l) for l in error["loc"] if l != "body")
        msg = error["msg"]
        messages.append(f"{loc}: {msg}" if loc else msg)
    return JSONResponse(
        status_code=422,
        content={"errors": {"body": messages if messages else ["Validation error"]}},
    )


# ── Routes ──────────────────────────────────────────────────────────────

from app.api.users import router as users_router  # noqa: E402
from app.api.articles import router as articles_router  # noqa: E402
from app.api.tags import router as tags_router  # noqa: E402
from app.api.profiles import router as profiles_router  # noqa: E402
from app.api.comments import router as comments_router  # noqa: E402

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
