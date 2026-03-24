"""Fixture pytest per Wave 1 — Auth + Articles CRUD.

Queste fixture forniscono helper riutilizzabili per i test.
I partecipanti possono usarle nei propri test locali.
"""


import uuid

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture()
def client() -> TestClient:
    """TestClient FastAPI pronto all'uso (con lifespan events)."""
    with TestClient(app) as c:
        yield c


def _unique_user_payload() -> dict:
    """Genera un payload di registrazione con username e email unici."""
    uid = uuid.uuid4().hex[:8]
    return {
        "user": {
            "username": f"user_{uid}",
            "email": f"user_{uid}@example.com",
            "password": "password123",
        }
    }


@pytest.fixture()
def registered_user(client: TestClient) -> dict:
    """Registra un utente e ritorna la response completa.

    Returns:
        {"user": {"email": ..., "token": ..., "username": ..., "bio": None, "image": None}}
    """
    payload = _unique_user_payload()
    response = client.post("/api/users", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "user" in data
    assert data["user"]["token"]
    return data


@pytest.fixture()
def auth_headers(registered_user: dict) -> dict:
    """Header di autenticazione per un utente registrato.

    Returns:
        {"Authorization": "Bearer <jwt>"}
    """
    token = registered_user["user"]["token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def sample_article(client: TestClient, auth_headers: dict) -> dict:
    """Crea un articolo di esempio e ritorna la response completa.

    Returns:
        {"article": {"slug": ..., "title": ..., ...}}
    """
    payload = {
        "article": {
            "title": "How to train your dragon",
            "description": "Ever wonder how?",
            "body": "You have to believe",
            "tagList": ["reactjs", "angularjs"],
        }
    }
    response = client.post("/api/articles", json=payload, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert "article" in data
    assert data["article"]["slug"]
    return data
