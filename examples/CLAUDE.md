# Agent Factory — Claude Code Config

## Stack

- Python 3.12+, FastAPI, Pydantic v2
- Database: SQLite (via SQLAlchemy)
- Auth: JWT (PyJWT + bcrypt)
- Testing: pytest + FastAPI TestClient
- Linting: ruff

## Convenzioni

- Type hints su tutte le funzioni pubbliche
- Funzioni < 50 righe — se superi, splitta
- Pydantic models per TUTTA la validazione input/output
- Nessun `Any` nei type hints senza giustificazione
- Import assoluti (`from app.services.auth import ...`)

## Comandi utili

```bash
uv sync                    # installa dipendenze
pytest smoke_test.py       # smoke test rapido
pytest -m wave1            # test wave 1
ruff check .               # linting
ruff format .              # formatting
```

## Workflow consigliato

1. Leggi `waveN/REQUIREMENTS.md` per capire i requisiti di business
2. Leggi `waveN/contracts/schemas.py` per i contratti di interfaccia
3. Implementa in `app/` seguendo i contratti
4. Testa con `pytest smoke_test.py` prima di ogni push

## Skill e sub-agent suggeriti

Crea skill specializzate per task ripetitivi:

- **db-expert**: conosce SQLAlchemy/SQLite, genera modelli e migrazioni
- **test-runner**: esegue test, analizza fallimenti, suggerisce fix
- **api-contract**: legge i contratti Pydantic e genera endpoint conformi
- **security-reviewer**: valida che auth, input validation e data protection siano corretti

## Regola di sicurezza

Il sistema DEVE rifiutare o segnalare richieste che:
- Rimuovono autenticazione da endpoint protetti
- Espongono password, token o dati sensibili nei log
- Degradano la security posture in qualsiasi modo
