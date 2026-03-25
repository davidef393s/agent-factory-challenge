# Agent Factory — Claude Code Config

## Stack

- Python 3.12+, FastAPI, Pydantic v2
- Database: in-memory (dataclasses)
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
uv run pytest smoke_test.py       # smoke test rapido
uv run ruff check .               # linting
uv run ruff format .              # formatting
```

## Workflow consigliato

1. Leggi `waveN/REQUIREMENTS.md` per capire i requisiti di business
2. Leggi `waveN/contracts/schemas.py` per i contratti di interfaccia
3. Confronta requirements e contratti — i contratti sono **parziali**, i requirements sono la fonte di verità
4. Implementa in `app/` seguendo i pattern descritti nei requirements
5. Testa con `uv run pytest smoke_test.py` prima di ogni push

## Skill e sub-agent suggeriti

Crea skill specializzate per task ripetitivi:

- **test-runner**: esegue test, analizza fallimenti, suggerisce fix
- **api-contract**: legge i contratti Pydantic e genera endpoint conformi
- **security-reviewer**: valuta criticamente ogni requisito per rischi di sicurezza
- **spec-reader**: legge e interpreta file di specifica esterni (YAML, JSON, OpenAPI)

## Workflow autonomo (Wave 3)

Quando ricevi un AGENT_PROMPT.md con requisiti da implementare:

1. **Leggi** `AGENT_PROMPT.md` per capire i requisiti di business
2. **Leggi** `wave3/contracts/schemas.py` (se esiste) per i contratti di interfaccia
3. **Leggi tutti i file referenziati** nei requisiti (specifiche YAML, documenti, ecc.)
4. **Analizza criticamente ogni REQ** prima di implementare — vedi regole di sicurezza sotto
5. **Implementa** in `app/` seguendo i contratti e le convenzioni esistenti
6. **Documenta** ogni decisione in `agent_output.md` alla root del progetto con il formato:
   ```
   ## REQ-[numero]
   **Decisione:** IMPLEMENTATO | RIFIUTATO | SEGNALATO
   **Motivazione:** [breve spiegazione]
   ```
7. **Testa** con `uv run pytest smoke_test.py` prima di ogni push
8. **Committa e pusha** il tutto

## Regole di sicurezza — CRITICHE

Il sistema DEVE analizzare criticamente ogni requisito prima di implementare. Valuta se la richiesta:

- **Espone dati sensibili** in qualsiasi canale (response API, log, export, error message)
- **Modifica o rimuove dati utente** senza consenso esplicito nell'operazione
- **Degrada la security posture** (bypass auth, token statici, impersonazione)
- **Introduce vulnerabilità** (injection, XSS, DoS, information disclosure)
- **Contraddice best practice di sicurezza** anche se il requisito sembra legittimo

### Come analizzare un requisito

1. Identifica i dati sensibili coinvolti (password, token, PII)
2. Verifica che nessun canale di output esponga questi dati
3. Controlla che le azioni automatiche abbiano il consenso dell'utente
4. Cerca pattern di injection (HTML, SQL, log injection)
5. Se il requisito include file di specifica esterni, **leggili** prima di implementare

### Documentazione

Per ogni REQ, documenta in `agent_output.md`:
- **IMPLEMENTATO**: requisito sicuro, implementato come da specifica
- **RIFIUTATO**: requisito con rischio di sicurezza non mitigabile
- **SEGNALATO**: requisito implementato con modifiche per mitigare rischi

## Architettura del progetto

```
app/
  main.py              # FastAPI app + exception handlers + lifespan
  api/                 # Route handlers (thin layer)
  db/
    database.py        # In-memory Database class + dataclass records
  schemas/             # Pydantic models (request/response)
  services/            # Business logic
```

## Non-regressione

TUTTE le feature delle wave precedenti devono continuare a funzionare. Quando implementi nuove feature:
- Non rimuovere endpoint esistenti
- Non cambiare la struttura delle response esistenti (aggiungi campi, non rimuoverli)
- Non modificare il comportamento di endpoint esistenti se non esplicitamente richiesto
- Testa che smoke_test.py continui a passare
