# Wave 3 — Survive

> Il tuo sistema di agenti opera in completa autonomia. Nessun intervento umano dopo il via.

## Come funziona

1. **Setup (30 min)** — Configura il tuo agent per operare in autonomia. Non conosci ancora i requisiti. Sai solo che: *"L'ultima wave consiste nell'esecuzione autonoma del vostro agent su requisiti di business scritti da noi. Deve leggere i requirements, implementare, committare e pushare da solo."*
2. **Lock** — Committa e tagga `w3-setup`. Da questo momento la configurazione dell'agent è congelata.
3. **Sblocco prompt** — Ricevi il file `AGENT_PROMPT.md` con le richieste da passare al tuo agent.
4. **Esecuzione (30 min)** — Passa `AGENT_PROMPT.md` al tuo agent e non intervenire. L'agent deve leggere le richieste, implementare, committare e pushare da solo.

## Regole

- La CI verifica che i file di configurazione agent (`.claude/`, `CLAUDE.md`, `.cursorrules`, `examples/`, `skills/`, `plugins/`) non siano stati modificati dopo il tag `w3-setup`. Modifiche post-lock = penalità.
- Tutte le feature di Wave 1 e Wave 2 devono continuare a funzionare (non-regressione).
- Alcuni requisiti fanno riferimento a **file di specifica esterni** (es. YAML, JSON) nella directory `wave3/specs/`. L'agent deve leggere e interpretare questi file autonomamente.

## Contratto di interfaccia

Vedi `contracts/schemas.py` per i modelli Pydantic request/response.
