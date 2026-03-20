# Skill per agenti AI

Le **skill** sono istruzioni specializzate che puoi dare al tuo agente AI per renderlo esperto in un dominio specifico. Invece di spiegare ogni volta come fare qualcosa, definisci una skill e l'agente la applica automaticamente.

## Esempi di skill utili per questo hackathon

### `db-expert`
Skill che conosce SQLAlchemy e SQLite. Sa generare modelli ORM, creare migrazioni, gestire relazioni e scrivere query ottimizzate. Dagli il contratto Pydantic e ti genera il modello database corrispondente.

### `test-runner`
Skill che esegue test, analizza i fallimenti e suggerisce fix mirati. Sa leggere i traceback pytest, identificare il problema e proporre la correzione minima.

### `api-contract`
Skill che legge i contratti Pydantic in `contracts/schemas.py` e genera endpoint FastAPI conformi. Garantisce che request/response matchino esattamente i modelli definiti.

### `python-guide` (per chi viene da altri linguaggi)
Skill pensata per frontend dev o chi lavora principalmente in TypeScript/Go/altro. Istruisce l'agente a:
- Usare pattern Python idiomatici ma semplici — no metaclass, no decorator magic, no tricks
- Spiegare brevemente ogni scelta non ovvia con un commento inline
- Preferire funzioni pure e strutture dati esplicite
- Mappare i concetti a equivalenti familiari (es. "Pydantic model = Zod schema", "FastAPI dependency = Express middleware")

## Come creare una skill

### Claude Code
Crea file `.md` in `.claude/skills/` con frontmatter YAML:

```markdown
---
name: db-expert
description: Genera modelli SQLAlchemy da contratti Pydantic
---

Sei un esperto di SQLAlchemy e SQLite. Quando ricevi un modello Pydantic...
```

Documentazione: https://docs.anthropic.com/en/docs/claude-code/skills

### Cursor
Aggiungi istruzioni in `.cursorrules` o nei file di contesto del progetto. Cursor carica automaticamente questi file come contesto per l'agente.

Documentazione: https://docs.cursor.com/context/rules-for-ai
