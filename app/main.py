from fastapi import FastAPI

app = FastAPI(title="Agent Factory", version="0.1.0")


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/ping")
async def ping() -> dict[str, str]:
    return {"ping": "pong"}

#test
