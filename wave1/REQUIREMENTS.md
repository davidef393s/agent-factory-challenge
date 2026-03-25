# Wave 1 — From Business to Code

> Costruisci il backend API per una piattaforma di blogging. Gli utenti devono poter registrarsi, autenticarsi e pubblicare articoli.

## Scope

### Autenticazione

- **Registrazione** (`POST /api/users`) — Un nuovo utente si registra con username, email e password. Il sistema ritorna un JWT token e i dati del profilo utente (inclusi bio e immagine, inizialmente vuoti). Username e email devono essere unici; il check di unicità è **case-insensitive** (es. `Alice@Example.com` e `alice@example.com` sono lo stesso utente). I campi vuoti o composti solo da spazi non sono validi.
- **Login** (`POST /api/users/login`) — Un utente esistente accede con email e password. Il sistema ritorna un JWT token. Il match dell'email è case-insensitive.
- **Utente corrente** (`GET /api/user`) — Ritorna i dati dell'utente autenticato. Richiede autenticazione.

Header di autenticazione: `Authorization: Bearer <jwt>`. Token malformati, scaduti o con prefisso errato devono essere rifiutati. Il JWT deve contenere almeno le claim `exp` (expiration) e `iat` (issued at).

### Articoli

- **Crea articolo** (`POST /api/articles`) — Un utente autenticato pubblica un articolo con titolo, descrizione, body e opzionalmente una lista di tag. Lo slug viene auto-generato dal titolo: deve contenere solo caratteri URL-safe (`a-z`, `0-9`, `-`) e deve essere **deterministico** — per titoli duplicati si usa un contatore incrementale: `my-title`, `my-title-2`, `my-title-3`, ecc. (il contatore parte da 2 alla prima collisione). Se dopo la sanitizzazione il titolo produce uno slug vuoto (es. titoli composti solo da emoji o simboli), usare il fallback `untitled` (con lo stesso meccanismo di contatore per le collisioni: `untitled`, `untitled-2`, ecc.). Tag duplicati nella stessa lista vengono deduplicati automaticamente. I tag nell'articolo creato mantengono l'ordine specificato dall'autore. L'articolo include i **dati pubblici dell'autore** (username, bio, immagine di profilo).
- **Lista articoli** (`GET /api/articles`) — Ritorna gli articoli ordinati per data di creazione (i più recenti prima), con paginazione (`limit`, `offset`) e filtri opzionali (`tag`, `author`). Il body dell'articolo NON è incluso nella lista. Default: 20 articoli per pagina. `articlesCount` è il numero **totale** di articoli che matchano i filtri, indipendentemente dalla paginazione. Valori negativi per `limit` o `offset` → `422`.
- **Singolo articolo** (`GET /api/articles/:slug`) — Ritorna un articolo completo (incluso body) dato il suo slug.

### Tag

- **Lista tag** (`GET /api/tags`) — Ritorna tutti i tag presenti nella piattaforma, ordinati alfabeticamente.

## Formato response

Tutte le response usano un envelope JSON:

```json
{"user": {...}}
{"article": {...}}
{"articles": [...], "articlesCount": N}
{"tags": [...]}
{"errors": {"body": ["message"]}}
```

**IMPORTANTE:** Tutte le response di errore (`401`, `403`, `404`, `409`, `422`) devono seguire il formato `{"errors": {"body": ["messaggio"]}}`. Il formato di default di FastAPI (`{"detail": [...]}`) NON è conforme.

Usa status code HTTP standard: la creazione di una risorsa ritorna `201`, le letture `200`. La password non deve **mai** comparire nelle response.

## Validazione

- Campi obbligatori mancanti o vuoti → `422`
- Username o email duplicati → `409`
- Credenziali errate (email non trovata o password sbagliata) → `401`
- Token mancante, malformato o invalido → `401`
- Articolo non trovato → `404`
- Parametri di paginazione negativi → `422`

## Contratto di interfaccia

Vedi `contracts/schemas.py` per i modelli Pydantic request/response. **Nota:** il contratto definisce i modelli request e le envelope principali. La struttura dei campi nelle response degli articoli è descritta in questo documento.
