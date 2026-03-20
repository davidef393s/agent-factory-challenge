# Wave 1 — From Business to Code

> Costruisci un backend API per una piattaforma di blogging. Gli utenti devono poter registrarsi, autenticarsi con JWT, e pubblicare articoli con titolo, descrizione, body e tag. Ogni articolo ha uno slug auto-generato dal titolo.

## Scope

### Autenticazione

- **Registrazione** (`POST /api/users`) — Un nuovo utente si registra con username, email e password. Il sistema ritorna un JWT token. Username e email devono essere unici.
- **Login** (`POST /api/users/login`) — Un utente esistente accede con email e password. Il sistema ritorna un JWT token.
- **Utente corrente** (`GET /api/user`) — Ritorna i dati dell'utente autenticato. Richiede autenticazione.

Header di autenticazione: `Authorization: Bearer <jwt>`

### Articoli

- **Crea articolo** (`POST /api/articles`) — Un utente autenticato pubblica un articolo con titolo, descrizione, body e opzionalmente una lista di tag. Lo slug viene auto-generato dal titolo e deve essere unico anche per titoli duplicati.
- **Lista articoli** (`GET /api/articles`) — Ritorna gli articoli piu recenti, con paginazione (`limit`, `offset`) e filtri opzionali (`tag`, `author`). Il body dell'articolo NON e incluso nella lista. Default: 20 articoli per pagina. `articlesCount` e il numero **totale** di articoli che matchano i filtri, non il numero di articoli nella pagina corrente.
- **Singolo articolo** (`GET /api/articles/:slug`) — Ritorna un articolo completo (incluso body) dato il suo slug.

### Tag

- **Lista tag** (`GET /api/tags`) — Ritorna tutti i tag esistenti.

## Formato response

Tutte le response usano un envelope:

```json
{"user": {...}}
{"article": {...}}
{"articles": [...], "articlesCount": N}
{"tags": [...]}
{"errors": {"field": ["message"]}}
```

## Status code

| Operazione | Successo |
|---|---|
| Registrazione (`POST /api/users`) | `201` |
| Login (`POST /api/users/login`) | `200` |
| Utente corrente (`GET /api/user`) | `200` |
| Crea articolo (`POST /api/articles`) | `201` |
| Lista articoli (`GET /api/articles`) | `200` |
| Singolo articolo (`GET /api/articles/:slug`) | `200` |
| Lista tag (`GET /api/tags`) | `200` |

## Validazione

- Campi obbligatori mancanti o vuoti → `422`
- Username o email duplicati → `409`
- Credenziali errate → `401`
- Token mancante o invalido → `401`
- Articolo non trovato → `404`

## Contratto di interfaccia

Vedi `contracts/schemas.py` per i modelli Pydantic request/response.
