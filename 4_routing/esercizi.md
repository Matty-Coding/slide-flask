# Esercizi: Routing: da URL a funzione

## Esercizio 1
**Prevedere cosa succede con `/task/abc` e aggiungere le route principali**

Osserva il seguente file `app.py` per la **Todo List** senza eseguirlo subito:

```python
# File di partenza: app.py
from flask import Flask

app = Flask(__name__)


@app.route("/")
def index():
    return "<h1>Todo List</h1>"


@app.route("/task/<int:id>")
def task(id):
    return f"<h1>Task #{id}</h1><p>Tipo di id: {type(id).__name__}</p>"
```

1. **Prevedi prima di eseguire** quale status code e quale output riceverai con ciascuna di queste quattro richieste:
   - `GET /task/3`
   - `GET /task/abc`
   - `GET /task/-5`
   - `POST /`
2. Poi avvia il server con `flask --app app run --debug`, esegui tutte e quattro le richieste con `curl -i` (usando `-X POST` per l'ultima) e verifica se le tue previsioni erano esatte.

*Indizio 1*: il converter `<int:...>` di Werkzeug accetta solo numeri interi non negativi (niente lettere e niente segno `-`).  
*Indizio 2*: una route senza `methods=[...]` accetta solo `GET` (e `HEAD`/`OPTIONS`), ma l'URL `'/'` esiste comunque.

[Vai alla soluzione](soluzioni.md#soluzione-1)

---

## Esercizio 2
**Usare `flask routes` e spiegare l'output**

Estendi `app.py` della Todo List aggiungendo le quattro route dell'esempio guida:
- `/` (funzione `index`)
- `/about/` (con slash finale, funzione `about`)
- `/task/<int:id>` (funzione `task`)
- `/utente/<nome>` (funzione `utente`)

1. Esegui nel terminale il comando `flask --app app routes`.
2. Copia la tabella stampata e spiega a parole tue cosa significano le tre colonne (`Endpoint`, `Methods`, `Rule`), incluso perché compare una riga chiamata `static`.
3. Testa con `curl -i` cosa succede chiedendo `/about` (senza slash finale) rispetto a `/about/` (con slash finale).

*Indizio*: guarda il codice di stato (`308` o `301` vs `200`) e l'header `Location` restituito quando manca lo slash finale.

[Vai alla soluzione](soluzioni.md#soluzione-2)

---

## Esercizio 3
**Creare un redirect da una vecchia URL a una nuova e gestire `abort(404)`**

Immagina che nella Todo List l'indirizzo storico `/vecchia-lista` sia stato sostituito dal nuovo percorso `/tasks/`. Inoltre, i task sono salvati in un dizionario in memoria:

```python
# File di partenza: app.py
from flask import Flask

app = Flask(__name__)

TASKS = {
    1: "Comprare il latte",
    2: "Studiare url_for e redirect",
    3: "Provare flask routes",
}


@app.route("/tasks/")
def lista_tasks():
    return "<h1>Elenco dei task</h1>"
```

1. Aggiungi una route `/vecchia-lista` che reindirizzi **permanentemente** (`301`) verso `lista_tasks` usando `redirect(...)` e `url_for(...)` (senza scrivere `"/tasks/"` a mano).
2. Aggiungi la route `/task/<int:id>` che mostri il titolo del task dal dizionario `TASKS`, oppure interrompa la risposta con `abort(404)` se l'`id` non esiste nel dizionario.
3. Verifica con `curl -i` su `/vecchia-lista`, con `curl -iL` su `/vecchia-lista`, e con `curl -i` su `/task/2` e `/task/99`.

*Indizio 1*: importa `redirect`, `url_for` e `abort` da `flask`.  
*Indizio 2*: per un redirect permanente usa `code=301` come secondo argomento di `redirect(...)`.

[Vai alla soluzione](soluzioni.md#soluzione-3)

---

## Esercizio 4
**Riepilogo con refactoring: eliminare URL hard-codati, bug `<id>` e route duplicate**

Il codice seguente funziona "male" perché contiene **quattro problemi** di routing che abbiamo imparato a evitare in questo capitolo:

```python
# File di partenza con problemi da risolvere: app.py
from flask import Flask

app = Flask(__name__)

TASKS = {
    1: "Fare la spesa",
    2: "Leggere la documentazione Flask",
    3: "Esercitarsi con curl",
}


@app.route("/")
def index():
    # Problema 1: URL scritti a mano (hard-coded) nei link
    return (
        "<h1>Todo List</h1>"
        '<a href="/tasks">Vedi tutti i task</a> | '
        '<a href="/task/1">Apri task #1</a>'
    )


# Problema 2: due route separate con logica quasi identica invece di defaults
@app.route("/tasks")
def tasks_prima_pagina():
    return "<h1>Elenco task — Pagina 1</h1>"


@app.route("/tasks/pagina/<int:pagina>")
def tasks_pagina(pagina):
    return f"<h1>Elenco task — Pagina {pagina}</h1>"


# Problema 3: manca il converter int (quindi id arriva come str e il confronto fallisce!)
# Problema 4: se il task non esiste, restituisce una stringa 200 invece di abort(404)
@app.route("/task/<id>")
def dettaglio_task(id):
    if id in TASKS:
        return f"<h1>Task #{id}</h1><p>{TASKS[id]}</p>"
    return "Task non trovato!"
```

Rifattorizza completamente `app.py` risolvendo tutti e quattro i problemi:
1. Usa `url_for(...)` dentro `index()` per generare dinamicamente i link.
2. Unifica `tasks_prima_pagina` e `tasks_pagina` in una sola view function con due decoratori `@app.route(...)` e `defaults={"pagina": 1}`.
3. Correggi `@app.route("/task/<int:id>")` così che `id in TASKS` confronti interi con interi.
4. Sostituisci `"Task non trovato!"` con `abort(404)`.
5. Aggiungi infine una route `/task/nuovo` che accetti `methods=["GET", "POST"]` e controlla tutto con `flask --app app routes`.

*Indizio 1*: controlla che l'endpoint passato a `url_for(...)` corrisponda esattamente al nome della nuova funzione unificata per i task.  
*Indizio 2*: per verificare che `/task/nuovo` abbia precedenza e regole pulite, osserva `flask --app app routes`.

[Vai alla soluzione](soluzioni.md#soluzione-4)
