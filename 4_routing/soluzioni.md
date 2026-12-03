# Soluzioni degli esercizi

## Soluzione 1

1. **Previsioni corrette**:
   - `GET /task/3` → **`200 OK`**, body `<h1>Task #3</h1><p>Tipo di id: int</p>`. Il converter `<int:id>` accetta `"3"` e lo trasforma in `int`.
   - `GET /task/abc` → **`404 Not Found`**. `"abc"` non è un numero intero valido, quindi la regola `/task/<int:id>` non corrisponde.
   - `GET /task/-5` → **`404 Not Found`**. Il converter `int` di Werkzeug accetta solo interi positivi (e `0`); il segno `-` non è accettato.
   - `POST /` → **`405 Method Not Allowed`**. L'URL `'/'` esiste, ma la route `index()` accetta di default solo `GET` (`HEAD`, `OPTIONS`).

2. **Comandi di verifica con `curl -i`**:

```bash
# 1. Intero valido -> 200 OK (id è di tipo int)
curl -i http://127.0.0.1:5000/task/3

# 2. Testo non numerico -> 404 Not Found
curl -i http://127.0.0.1:5000/task/abc

# 3. Numero negativo -> 404 Not Found (il converter int accetta solo >= 0)
curl -i http://127.0.0.1:5000/task/-5

# 4. Metodo POST su route solo GET -> 405 Method Not Allowed
curl -i -X POST http://127.0.0.1:5000/
```

[Torna all'esercizio](esercizi.md#esercizio-1)

---

## Soluzione 2

Codice completo di `app.py`:

```python
# File: app.py
from flask import Flask

app = Flask(__name__)


# Route principale "/"
@app.route("/")
def index():
    return "<h1>Todo List — Home</h1>"


# Route con slash finale: /about redirige automaticamente verso /about/
@app.route("/about/")
def about():
    return "<h1>Informazioni su Todo List</h1>"


# Route dinamica con converter int
@app.route("/task/<int:id>")
def task(id):
    return f"<h1>Dettaglio Task #{id}</h1>"


# Route dinamica con converter di default (string)
@app.route("/utente/<nome>")
def utente(nome):
    return f"<h1>Task di {nome}</h1>"
```

1. **Comando `flask --app app routes` e spiegazione delle colonne**:

```bash
# Stampa la tabella di tutte le regole registrate nell'app
flask --app app routes
```

Output atteso:

```text
Endpoint  Methods  Rule
--------  -------  -----------------------
about     GET      /about/
index     GET      /
static    GET      /static/<path:filename>
task      GET      /task/<int:id>
utente    GET      /utente/<nome>
```

- **`Endpoint`**: nome identificativo della regola (coincide di default col nome della funzione, usato da `url_for`). La riga `static` viene creata automaticamente da Flask per servire file statici (CSS, immagini, JS) dalla cartella `static/`.
- **`Methods`**: metodi HTTP consentiti sulla route (`GET`; `HEAD` e `OPTIONS` ci sono ma vengono nascosti per compattezza).
- **`Rule`**: il modello di percorso URL registrato in `app.url_map`.

2. **Verifica dello slash finale con `curl -i`**:

```bash
# Senza slash finale: Flask risponde 308 Permanent Redirect con Location verso /about/
curl -i http://127.0.0.1:5000/about

# Con slash finale: Flask risponde direttamente 200 OK
curl -i http://127.0.0.1:5000/about/
```

[Torna all'esercizio](esercizi.md#esercizio-2)

---

## Soluzione 3

Codice completo di `app.py`:

```python
# File: app.py
# Importa Flask insieme ad abort, redirect e url_for
from flask import Flask, abort, redirect, url_for

app = Flask(__name__)

# Dizionario in memoria dei task della Todo List
TASKS = {
    1: "Comprare il latte",
    2: "Studiare url_for e redirect",
    3: "Provare flask routes",
}


# Nuova route canonica per l'elenco dei task
@app.route("/tasks/")
def lista_tasks():
    return "<h1>Elenco dei task</h1>"


# Vecchia route: reindirizza permanentemente (301) verso lista_tasks usando url_for
@app.route("/vecchia-lista")
def vecchia_lista():
    return redirect(url_for("lista_tasks"), code=301)


# Dettaglio del singolo task: restituisce 404 se l'id non è presente in TASKS
@app.route("/task/<int:id>")
def dettaglio_task(id):
    if id not in TASKS:
        # Interrompe subito l'esecuzione e invia 404 Not Found
        abort(404)
    return f"<h1>Task #{id}</h1><p>{TASKS[id]}</p>"
```

Comandi `curl` per la verifica:

```bash
# 1. Mostra 301 MOVED PERMANENTLY e header Location: /tasks/
curl -i http://127.0.0.1:5000/vecchia-lista

# 2. Segue automaticamente il redirect (-L) fino al 200 OK finale di /tasks/
curl -iL http://127.0.0.1:5000/vecchia-lista

# 3. Task esistente -> 200 OK
curl -i http://127.0.0.1:5000/task/2

# 4. Task inesistente -> abort(404) produce 404 Not Found
curl -i http://127.0.0.1:5000/task/99
```

[Torna all'esercizio](esercizi.md#esercizio-3)

---

## Soluzione 4

Codice rifattorizzato di `app.py` con tutti e quattro i problemi risolti e la nuova route `/task/nuovo`:

```python
# File: app.py (versione rifattorizzata)
# Importa gli strumenti di routing e gestione risposte/errori
from flask import Flask, abort, url_for

app = Flask(__name__)

# Dizionario dei task con chiavi intere
TASKS = {
    1: "Fare la spesa",
    2: "Leggere la documentazione Flask",
    3: "Esercitarsi con curl",
}


# Home: usa url_for al posto degli URL scritti a mano
@app.route("/")
def index():
    # Costruisce dinamicamente gli URL a partire dai nomi delle funzioni (endpoint)
    url_elenco = url_for("lista_tasks")
    url_task_1 = url_for("dettaglio_task", id=1)
    url_nuovo = url_for("nuovo_task")
    return (
        "<h1>Todo List</h1>"
        f'<p><a href="{url_elenco}">Vedi tutti i task</a> | '
        f'<a href="{url_task_1}">Apri task #1</a> | '
        f'<a href="{url_nuovo}">Nuovo task</a></p>'
    )


# Unifica le due route in una sola view usando defaults={"pagina": 1}
@app.route("/tasks", defaults={"pagina": 1})
@app.route("/tasks/pagina/<int:pagina>")
def lista_tasks(pagina):
    return f"<h1>Elenco task — Pagina {pagina}</h1>"


# Route statica specifica per creare un nuovo task (accetta GET e POST)
@app.route("/task/nuovo", methods=["GET", "POST"])
def nuovo_task():
    return "<h1>Crea un nuovo task (GET/POST)</h1>"


# Usa <int:id> per confrontare interi con interi e abort(404) se assente
@app.route("/task/<int:id>")
def dettaglio_task(id):
    # Ora id è un int, quindi il confronto con le chiavi di TASKS funziona correttamente
    if id not in TASKS:
        abort(404)
    return f"<h1>Task #{id}</h1><p>{TASKS[id]}</p>"
```

Verifica dal terminale con `flask --app app routes` e `curl -i`:

```bash
# Mostra tutte le regole registrate, gli endpoint e i metodi (nota GET, POST su /task/nuovo)
flask --app app routes

# Verifica il task 1 (200 OK), un task mancante (404) e la pagina di default (/tasks -> Pagina 1)
curl -i http://127.0.0.1:5000/task/1
curl -i http://127.0.0.1:5000/task/999
curl -i http://127.0.0.1:5000/tasks
curl -i -X POST http://127.0.0.1:5000/task/nuovo
```

[Torna all'esercizio](esercizi.md#esercizio-4)
