# Soluzioni 

## Soluzione 1

File `app.py` aggiornato con titolo e paragrafo HTML per la Todo List:

```python
# File: app.py
# Importa la classe Flask dal pacchetto flask
from flask import Flask

# Crea l'istanza dell'applicazione passando il nome del modulo corrente
app = Flask(__name__)


# Registra l'URL "/" associandolo alla view function home
@app.route("/")
def home():
    # Restituisce una stringa HTML valida con titolo h1 e paragrafo p
    return "<h1>Todo List</h1><p>Server Flask attivo.</p>"
```

Comandi da eseguire nei due terminali:

```bash
# Terminale 1: avvia il server in modalità debug
flask --app app run --debug
```

```bash
# Terminale 2: invia una richiesta alla route esistente "/" e a una inesistente
curl -i http://127.0.0.1:5000/
curl -i http://127.0.0.1:5000/inesistente
```

Output atteso nel Terminale 1 (righe di log):

```text
127.0.0.1 - - [01/Dec/2026 20:45:00] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [01/Dec/2026 20:45:04] "GET /inesistente HTTP/1.1" 404 -
```

Significato dei campi:
- `127.0.0.1`: indirizzo IP del client (il nostro PC locale).
- `[01/Dec/2026 ...]`: data e ora in cui è arrivata la richiesta.
- `"GET / HTTP/1.1"` e `"GET /inesistente HTTP/1.1"`: metodo HTTP (`GET`), percorso richiesto e versione del protocollo.
- `200`: la route `'/'` esiste in `app.url_map` e Flask ha risposto con successo.
- `404`: il percorso `'/inesistente'` non corrisponde a nessuna regola registrata.

[Torna all'esercizio](esercizi.md#esercizio-1)

---

## Soluzione 2

Ecco le risposte corrette da confrontare con le tue previsioni:

1. **Output di `print("Mappa URL:", app.url_map)`**:  
   `Mappa URL: Map([<Rule '/' (GET, OPTIONS, HEAD) -> indice_todolist>])`  
   Il decoratore `@app.route("/")` registra la regola `'/'` collegandola al nome della funzione `indice_todolist`.
2. **Avvio con `flask run` senza `--app app_test`**:  
   Flask fallirà con l'errore `Error: Could not locate a Flask application...` (a meno che nella stessa cartella non esista per caso un altro `app.py`), perché Flask cerca automaticamente solo `app.py` o `wsgi.py`, non `app_test.py`.
3. **Status code di `curl -i http://127.0.0.1:5000/` avviando con `flask --app app_test run`**:  
   **`500 Internal Server Error`**, perché l'eccezione Python all'interno della view non viene gestita e manda in errore la richiesta.
4. **Eccezione nell'ultima riga del traceback**:  
   `NameError: name 'stato_server' is not defined` (la variabile `stato_server` usata nella f-string non esiste).

Comandi per verificare le previsioni:

```bash
# Mostra l'errore di ricerca automatica (se nella cartella non c'è app.py)
flask run

# Avvia correttamente specificando il nome del modulo senza .py
flask --app app_test run
```

```bash
# Nel secondo terminale, osserva lo status HTTP/1.1 500 INTERNAL SERVER ERROR
curl -i http://127.0.0.1:5000/
```

[Torna all'esercizio](esercizi.md#esercizio-2)

---

## Soluzione 3

Modifichiamo `app.py` restituendo una tupla `(body, status_code, headers)` per impostare `Content-Type: text/plain; charset=utf-8`:

```python
# File: app.py
from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    # Restituisce testo semplice, status code 200 e header Content-Type personalizzato
    return (
        "Todo List: server attivo sulla porta 5001",
        200,
        {"Content-Type": "text/plain; charset=utf-8"},
    )
```

Avvio del server sulla porta `5001` in modalità debug:

```bash
# Avvia Flask sulla porta 5001 con debug e reloader attivi
flask --app app run --port 5001 --debug
```

Verifica dal secondo terminale con `curl -i`:

```bash
# Controlla status code, header Content-Type e body sulla porta 5001
curl -i http://127.0.0.1:5001/
```

Output atteso di `curl -i`:

```http
HTTP/1.1 200 OK
Server: Werkzeug/3.x.x Python/3.x.x
Date: ...
Content-Type: text/plain; charset=utf-8
Content-Length: 42
Connection: close

Todo List: server attivo sulla porta 5001
```

[Torna all'esercizio](esercizi.md#esercizio-3)

---

## Soluzione 4

1. **Avvio del file `todo_server.py` sulla porta `5050` con `--debug`**:

```bash
# Specifica il modulo todo_server, la porta 5050 e la modalità debug
flask --app todo_server run --port 5050 --debug
```

2. **Richiesta iniziale (con l'errore intenzionale `5 / 0`)**:

```bash
# Invia una richiesta GET alla porta 5050; restituirà 500 Internal Server Error
curl -i http://127.0.0.1:5050/
```

3. **Lettura del traceback dal basso verso l'alto**:
   - **Ultima riga (tipo di errore)**: `ZeroDivisionError: division by zero`
   - **Ultimo file tuo (dove nasce l'errore)**: `File ".../todolist/todo_server.py", line 10, in pagina_iniziale`
   - **Istruzione responsabile**: `totale_task = 5 / 0`
   - **Log di accesso**: `"GET / HTTP/1.1" 500 -`

4. **Correzione di `todo_server.py` (senza fermare il server)**:

```python
# File: todo_server.py (versione corretta)
# Importa la classe Flask
from flask import Flask

# Crea l'istanza dell'applicazione WSGI
app = Flask(__name__)


# Registra la route principale "/"
@app.route("/")
def pagina_iniziale():
    # Imposta un numero valido di task invece di dividere per zero
    totale_task = 3
    # Restituisce HTML valido (Flask userà status 200 e Content-Type text/html)
    return f"<h1>Todo List ({totale_task} task)</h1><p>Applicazione pronta.</p>"
```

5. **Verifica del reloader e della risposta corretta**:
   Appena salvi `todo_server.py`, nel terminale del server compare:

```text
 * Detected change in '.../todolist/todo_server.py', reloading
 * Restarting with stat
```

Ripetendo `curl -i http://127.0.0.1:5050/`, ottieni:

```http
HTTP/1.1 200 OK
...
Content-Type: text/html; charset=utf-8
...

<h1>Todo List (3 task)</h1><p>Applicazione pronta.</p>
```

[Torna all'esercizio](esercizi.md#esercizio-4)
