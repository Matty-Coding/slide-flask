# Soluzioni degli esercizi

## Soluzione 1

Codice completo di `app.py` con filtro per `stato` e `limite` tramite `request.args.get`:

```python
# File: app.py
# Importa Flask e l'oggetto proxy request
from flask import Flask, request

app = Flask(__name__)

# Elenco iniziale dei task in memoria
TASKS = [
    {"id": 1, "titolo": "Studiare request.args", "completato": False},
    {"id": 2, "titolo": "Provare curl -i", "completato": True},
    {"id": 3, "titolo": "Capire make_response", "completato": False},
]


@app.route("/tasks")
def elenco_tasks():
    # Legge 'stato' dalla query string; se manca vale "tutti"
    stato = request.args.get("stato", default="tutti")
    # Legge 'limite' convertendolo in int; se manca o non è numerico vale 10
    limite = request.args.get("limite", default=10, type=int)

    # Filtra i task in base al parametro 'stato'
    if stato == "attivi":
        filtrati = [t for t in TASKS if not t["completato"]]
    elif stato == "completati":
        filtrati = [t for t in TASKS if t["completato"]]
    else:
        filtrati = TASKS

    # Applica il limite massimo di elementi da mostrare
    visibili = filtrati[:limite]
    voci = "".join(f"<li>#{t['id']} - {t['titolo']}</li>" for t in visibili)
    return f"<h1>Task ({stato}, max {limite})</h1><ul>{voci}</ul>"
```

Comandi `curl -i` di verifica:

```bash
# 1. Nessun parametro: mostra tutti i 3 task (default stato="tutti", limite=10)
curl -i http://127.0.0.1:5000/tasks

# 2. Filtra solo i task non completati (id 1 e 3)
curl -i "http://127.0.0.1:5000/tasks?stato=attivi"

# 3. Filtra i completati con limite 1
curl -i "http://127.0.0.1:5000/tasks?stato=completati&limite=1"

# 4. Valore non intero per limite: type=int ricade sul default 10 senza errori
curl -i "http://127.0.0.1:5000/tasks?limite=abc"
```

[Torna all'esercizio](esercizi.md#esercizio-1)

---

## Soluzione 2

Codice completo di `app.py` con `POST /tasks/crea`, controllo su `request.form`, `abort(400)` e risposta `201 Created` con `Location`:

```python
# File: app.py
# Importa gli strumenti per gestire richieste POST, errori 400, JSON e URL dinamici
from flask import Flask, abort, jsonify, request, url_for

app = Flask(__name__)

# Lista in memoria dei task
TASKS = [
    {"id": 1, "titolo": "Studiare request.form"},
    {"id": 2, "titolo": "Restituire 201 Created"},
]


# Route di dettaglio usata per costruire l'header Location con url_for
@app.route("/task/<int:id>")
def dettaglio_task(id):
    for task in TASKS:
        if task["id"] == id:
            return jsonify(task)
    abort(404)


# Route POST per creare un nuovo task leggendo il campo 'titolo' dal body (form)
@app.route("/tasks/crea", methods=["POST"])
def crea_task():
    # Legge 'titolo' dal body del form e rimuove spazi superflui
    titolo = request.form.get("titolo", "").strip()
    # Se il titolo è vuoto o mancante, interrompe con 400 Bad Request
    if not titolo:
        abort(400)

    # Calcola il nuovo ID progressivo e salva il task in memoria
    nuovo_id = len(TASKS) + 1
    TASKS.append({"id": nuovo_id, "titolo": titolo})

    # Costruisce la Response JSON con status 201 Created e header Location
    risposta = jsonify({"messaggio": "Task creato", "id": nuovo_id, "titolo": titolo})
    risposta.status_code = 201
    risposta.headers["Location"] = url_for("dettaglio_task", id=nuovo_id)
    return risposta
```

Verifica dal terminale con `curl -i`:

```bash
# 1. Richiesta POST senza campo 'titolo': restituisce 400 Bad Request
curl -i -X POST http://127.0.0.1:5000/tasks/crea

# 2. Richiesta POST con 'titolo' nel body (-d): restituisce 201 Created e Location: /task/3
curl -i -X POST -d "titolo=Comprare il caffe" http://127.0.0.1:5000/tasks/crea
```

[Torna all'esercizio](esercizi.md#esercizio-2)

---

## Soluzione 3

Codice completo di `app.py` con `/preferenza` (che salva il cookie) e `/info` (che risponde in JSON con header personalizzati e legge il cookie):

```python
# File: app.py
from flask import Flask, jsonify, make_response, request

app = Flask(__name__)


# Imposta il cookie 'filtro_preferito' leggendo ?filtro=... dalla query string
@app.route("/preferenza")
def imposta_preferenza():
    # Legge il parametro opzionale dalla query string
    filtro = request.args.get("filtro", default="tutti")
    # Crea la Response per poter allegare l'header Set-Cookie
    resp = make_response(f"<h1>Preferenza salvata: {filtro}</h1>")
    # Salva il cookie per 1 ora (3600 secondi)
    resp.set_cookie("filtro_preferito", filtro, max_age=3600)
    return resp


# Restituisce JSON con il cookie letto da request.cookies e header personalizzati
@app.route("/info")
def info():
    # Legge il cookie inviato dal client (o "tutti" se non ancora impostato)
    filtro_attuale = request.cookies.get("filtro_preferito", "tutti")
    risposta = jsonify(
        {
            "app": "Todo List",
            "versione": "1.0",
            "filtro_preferito": filtro_attuale,
        }
    )
    # Imposta gli header personalizzati sulla risposta JSON
    risposta.headers["Cache-Control"] = "no-store"
    risposta.headers["X-App"] = "TodoList"
    return risposta
```

Verifica con `curl -i`:

```bash
# 1. Imposta il cookie 'filtro_preferito=attivi' e lo salva in cookies.txt (osserva Set-Cookie)
curl -i -c cookies.txt "http://127.0.0.1:5000/preferenza?filtro=attivi"

# 2. Chiama /info inviando cookies.txt: JSON contiene "filtro_preferito": "attivi"
#    e gli header includono Content-Type: application/json, Cache-Control: no-store, X-App: TodoList
curl -i -b cookies.txt http://127.0.0.1:5000/info
```

[Torna all'esercizio](esercizi.md#esercizio-3)

---

## Soluzione 4

1. **Previsioni sugli errori del codice originale (`app_fragile.py`)**:
   - `GET /saluta` senza `?nome=...`: restituisce **`400 Bad Request`**, perché `request.args["nome"]` solleva `BadRequestKeyError` quando la chiave manca.
   - `GET /api/stato`: restituisce status `200 OK`, ma con **`Content-Type: text/html; charset=utf-8`** (errato per un endpoint JSON!), perché è stata restituita una stringa invece di usare `jsonify`.
   - `GET /tema?tema=scuro`: `tema` vale sempre **`"chiaro"`**, perché `request.form` legge solo il body `POST` e ignora la query string `?tema=scuro` (che sta in `request.args`). Inoltre, non usando `make_response(...).set_cookie(...)`, non viene inviato nessun header `Set-Cookie` al browser.

2. **Codice rifattorizzato (`app.py`)** con l'aggiunta della route `/profilo`:

```python
# File: app.py (versione rifattorizzata e corretta)
from flask import Flask, jsonify, make_response, request

app = Flask(__name__)


# 1. Usa .get() con default sicuro invece di request.args["nome"]
@app.route("/saluta")
def saluta():
    nome = request.args.get("nome", default="Ospite")
    return f"<h1>Ciao, {nome}</h1>"


# 2. Usa jsonify() per impostare Content-Type: application/json e Cache-Control
@app.route("/api/stato")
def stato():
    risposta = jsonify({"app": "Todo List", "attiva": True})
    risposta.headers["Cache-Control"] = "no-store"
    return risposta


# 3. Legge la query string con request.args.get e salva il cookie con make_response
@app.route("/tema")
def imposta_tema():
    tema = request.args.get("tema", default="chiaro")
    resp = make_response(f"<h1>Tema salvato: {tema}</h1>")
    resp.set_cookie("tema", tema, max_age=3600)
    return resp


# 4. Legge il cookie 'tema' e l'header 'User-Agent' dalla richiesta corrente
@app.route("/profilo")
def profilo():
    tema_attivo = request.cookies.get("tema", "chiaro")
    user_agent = request.headers.get("User-Agent", "Sconosciuto")
    return (
        "<h1>Profilo Todo List</h1>"
        f"<p>Tema attivo (da cookie): {tema_attivo}</p>"
        f"<p>Client (User-Agent): {user_agent}</p>"
    )
```

Verifica dal terminale con `curl -i`:

```bash
# /saluta senza parametri ora risponde 200 OK con "Ciao, Ospite"
curl -i http://127.0.0.1:5000/saluta

# /api/stato risponde con Content-Type: application/json e Cache-Control: no-store
curl -i http://127.0.0.1:5000/api/stato

# Imposta il cookie tema=scuro e poi lo rilegge su /profilo
curl -i -c cookies.txt "http://127.0.0.1:5000/tema?tema=scuro"
curl -i -b cookies.txt http://127.0.0.1:5000/profilo
```

[Torna all'esercizio](esercizi.md#esercizio-4)
