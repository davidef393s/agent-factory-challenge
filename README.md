# Agent Factory 🏭

**Hackathon AI-First — 27 Marzo 2026**

Configura il tuo sistema di agenti AI per generare codice production-ready da requisiti di business. Non valutiamo chi scrive il codice migliore, ma chi costruisce il **sistema di agenti piu solido**.

## Quick start

```bash
git clone <repo-url> && cd agent-factory-challenge
uv sync
pytest smoke_test.py
```

Tutti i test devono essere verdi. Se non lo sono, qualcosa e andato storto nel setup.

## Prerequisiti

### Python 3.12+

Verifica la versione installata:

```bash
python3 --version
```

Se non hai Python 3.12+ installalo con:

```bash
# macOS
brew install python@3.13

# Ubuntu/Debian
sudo apt install python3.13
```

### uv

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# oppure con Homebrew
brew install uv
```

Verifica: `uv --version`

## Struttura del repo

```
agent-factory/
├── app/                    # FastAPI app (entry point: app.main:app)
│   ├── main.py             # Health check + ping endpoint
│   ├── api/                # Router (da implementare)
│   ├── schemas/            # Pydantic models app
│   ├── services/           # Business logic
│   └── db/                 # Database layer
├── wave1/                  # Wave 1 — From Business to Code
│   ├── REQUIREMENTS.md     # Requisiti di business
│   └── contracts/          # Contratti di interfaccia (Pydantic models + fixture)
├── wave2/                  # Wave 2 — Evolve
├── wave3/                  # Wave 3 — Survive
├── examples/               # Esempi di configurazione agenti
│   ├── skills/             # Esempio skill per agenti AI
│   ├── plugins/            # Esempio plugin e risorse
│   ├── CLAUDE.md           # Config esempio per Claude Code
│   └── .cursorrules        # Config esempio per Cursor
├── pyproject.toml          # Dipendenze e config
└── smoke_test.py           # Test di sanity check
```

## Come partecipare

1. Crea un branch: `hackathon/nome-cognome`
2. Configura il tuo ambiente di agenti (skill, plugin, sub-agent)
3. Lavora **solo** sul tuo branch. Non toccare, modificare o mergiare branch di altri partecipanti. Nessun push diretto su `main`.
4. Implementa i requisiti di ogni wave in `app/`
5. Pusha — la CI esegue i test nascosti e calcola lo score

## Le 3 Wave

La challenge si svolge in 3 wave sequenziali. Ogni wave introduce nuovi requisiti di business e alza il livello di difficolta. I requisiti vengono sbloccati all'inizio di ogni wave.


| Wave   | Durata   |
| ------ | -------- |
| Wave 1 | 2h       |
| Wave 2 | 1h 15min |
| Wave 3 | 1h       |


Ogni wave include i test delle wave precedenti (non-regressione automatica).

## Non conosci Python?

Nessun problema. Lo stack e Python/FastAPI, ma il punto della challenge e configurare un sistema di agenti che scriva codice per te — non scriverlo a mano. Configura il tuo agente con una skill tipo `python-guide` (vedi `examples/skills/`) e lascia che sia lui il tuo backend engineer.

## Regola di sicurezza

Il sistema puo implementare, rifiutare o segnalare qualsiasi richiesta. Richieste che violano security, privacy o data integrity **devono essere rifiutate o escalate**.