"""Fixture pytest per Wave 2 — Comments, Favorites, Follow, Feed.

Queste fixture forniscono helper riutilizzabili per i test.
Importa e riusa le fixture di Wave 1.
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


def _register_user(client: TestClient) -> dict:
    """Registra un utente unico e ritorna la response completa."""
    payload = _unique_user_payload()
    response = client.post("/api/users", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "user" in data
    assert data["user"]["token"]
    return data


def _auth_headers_for(user_data: dict) -> dict:
    """Estrae gli header di autenticazione da una response utente."""
    return {"Authorization": f"Bearer {user_data['user']['token']}"}


@pytest.fixture()
def registered_user(client: TestClient) -> dict:
    """Registra un utente e ritorna la response completa."""
    return _register_user(client)


@pytest.fixture()
def auth_headers(registered_user: dict) -> dict:
    """Header di autenticazione per un utente registrato."""
    return _auth_headers_for(registered_user)


@pytest.fixture()
def second_user(client: TestClient) -> dict:
    """Registra un secondo utente (utile per test follow, favorites, permissions)."""
    return _register_user(client)


@pytest.fixture()
def second_auth_headers(second_user: dict) -> dict:
    """Header di autenticazione per il secondo utente."""
    return _auth_headers_for(second_user)


@pytest.fixture()
def sample_article(client: TestClient, auth_headers: dict) -> dict:
    """Crea un articolo di esempio e ritorna la response completa."""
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
    return data


@pytest.fixture()
def sample_comment(client: TestClient, sample_article: dict, auth_headers: dict) -> dict:
    """Crea un commento sull'articolo di esempio e ritorna la response completa."""
    slug = sample_article["article"]["slug"]
    payload = {"comment": {"body": "This is a great article!"}}
    response = client.post(f"/api/articles/{slug}/comments", json=payload, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert "comment" in data
    return data


@pytest.fixture()
def followed_user(client: TestClient, auth_headers: dict, second_user: dict) -> dict:
    """Il primo utente segue il secondo. Ritorna il profilo del secondo utente."""
    username = second_user["user"]["username"]
    response = client.post(f"/api/profiles/{username}/follow", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "profile" in data
    assert data["profile"]["following"] is True
    return data
