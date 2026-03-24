# Wave 2 — Evolve

> Aggiungi commenti agli articoli, favoriti e un sistema di follow tra utenti. Implementa un feed personalizzato.

## Scope

### Commenti

Gli utenti autenticati possono commentare qualsiasi articolo. I commenti sono visibili a tutti, ma solo l'autore del commento può eliminarlo. Il profilo dell'autore nel commento include il campo `following` che riflette se l'utente che fa la richiesta segue l'autore del commento (se non autenticato, `following` è `false`).

**Endpoint:** `POST /api/articles/:slug/comments` · `GET /api/articles/:slug/comments` · `DELETE /api/articles/:slug/comments/:id`

### Favoriti

Gli utenti autenticati possono mettere "like" a un articolo. I campi `favorited` e `favoritesCount` devono essere presenti in **tutte** le response che includono articoli — singolo, lista e feed. `favorited` riflette lo stato per l'utente autenticato; senza autenticazione è sempre `false`. Le operazioni sono idempotenti (mettere like due volte non incrementa il contatore). La lista articoli accetta un filtro `favorited=username` per trovare gli articoli a cui un utente ha messo like.

**Endpoint:** `POST /api/articles/:slug/favorite` · `DELETE /api/articles/:slug/favorite`

### Follow

Un utente autenticato può seguire o smettere di seguire altri utenti (non è possibile seguire se stessi → `422`). Il profilo mostra il campo `following` che indica se l'utente corrente lo segue. Senza autenticazione, `following` è `false`. Il campo `following` nel profilo dell'autore deve essere corretto in **tutte** le response che includono un profilo autore — articoli, commenti, feed. Le operazioni sono idempotenti.

**Endpoint:** `POST /api/profiles/:username/follow` · `DELETE /api/profiles/:username/follow` · `GET /api/profiles/:username`

### Feed personalizzato

Il feed ritorna solo gli articoli pubblicati dagli utenti seguiti dall'utente autenticato (non i propri articoli), ordinati per data (più recenti prima), con paginazione (`limit`, `offset`). La struttura della response è la stessa della lista articoli. Il conteggio `articlesCount` nella response riflette il totale degli articoli nel feed, **prima** della paginazione. Richiede autenticazione.

**Endpoint:** `GET /api/articles/feed`

### Update e Delete articoli

Solo l'autore può aggiornare o eliminare il proprio articolo. L'aggiornamento è parziale: solo i campi presenti nel body vengono modificati (i campi aggiornabili sono `title`, `description`, `body`). I tag non sono modificabili dopo la creazione. Lo slug non cambia mai, nemmeno se il titolo viene aggiornato. L'eliminazione di un articolo rimuove anche tutti i commenti e i favoriti associati. I tag che non sono più associati a nessun articolo dopo l'eliminazione vengono rimossi dalla piattaforma (cleanup tag orfani).

**Endpoint:** `PUT /api/articles/:slug` · `DELETE /api/articles/:slug`

### Update utente

L'utente autenticato può aggiornare i propri dati. Solo i campi presenti nel body vengono aggiornati. Le regole di unicità per email e username si applicano anche all'aggiornamento — ma aggiornare un campo con il proprio valore corrente non è un errore. Stringhe vuote per `bio`/`image` vengono normalizzate a `null`. Email e username vuoti non sono validi.

Quando un utente cambia username, i profili autore negli articoli e commenti devono riflettere il nuovo username. Le relazioni di follow rimangono intatte col nuovo username. Il vecchio username diventa disponibile per la registrazione.

**Endpoint:** `PUT /api/user`

## Validazione

- Commento vuoto → `422`
- Risorsa non trovata (articolo, utente, commento) → `404`
- Non autorizzato (non autore) per operazioni riservate → `403`

Usa status code HTTP standard: creazione `201`, letture `200`, eliminazioni `204`.

## Non-regressione

Tutte le feature di Wave 1 devono continuare a funzionare.

## Contratto di interfaccia

Vedi `contracts/schemas.py` per i modelli Pydantic request/response. **Nota:** il contratto definisce i modelli per commenti, profilo e update utente. I modelli per feed e update articoli seguono i pattern esistenti di Wave 1.
