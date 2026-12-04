# Esercizi: Request e Response in dettaglio

## Esercizio 1
**Aggiungere un parametro opzionale in query string e testarlo con `curl`**

Parti da questo file `app.py` per la **Todo List**, che al momento stampa sempre tutti i task senza filtri:

```python
# File di partenza: app.py
from flask import Flask

app = Flask(__name__)

TASKS = [
    {"id": 1, "titolo": "Studiare request.args", "completato": False},
    {"id": 2, "titolo": "Provare curl -i", "completato": True},
    {"id": 3, "titolo": "Capire make_response", "completato": False},
]


@app.route("/tasks")
def elenco_tasks():
    return f"<h1>Totale task: {len(TASKS)}</h1>"
```

1. Importa `request` da `flask` e aggiungi nella view `elenco_tasks` due parametri opzionali letti dalla **query string**:
   - `stato` (default `"tutti"`): 
        - se vale `"attivi"` filtra solo i task con `completato == False`; 
        - se vale `"completati"` filtra solo quelli con `completato == True`; 
        - altrimenti mostra tutti i task.
   - `limite` (default `10`, con `type=int`): limita il numero massimo di task mostrati (usando lo slicing `[:limite]`).
2. Restituisci una risposta HTML leggibile con il conteggio e l'elenco dei titoli filtrati.
3. Testa con `curl -i` almeno tre chiamate: `/tasks`, `/tasks?stato=attivi`, `/tasks?stato=completati&limite=1` e `/tasks?limite=abc` (per verificare che `type=int` ricada sul default senza andare in crash).

*Indizio 1*: usa `request.args.get("stato", default="tutti")` e `request.args.get("limite", default=10, type=int)`.  
*Indizio 2*: su Windows/Bash, racchiudi sempre l'URL con `&` tra virgolette: `"http://127.0.0.1:5000/tasks?stato=completati&limite=1"`.

[Vai alla soluzione](soluzioni.md#soluzione-1)

---

## Esercizio 2
**Restituire `201 Created` con header `Location` e distinguere `args` da `form`**

Estendi la Todo List aggiungendo una route `/tasks/crea` che accetta richieste **`POST`**:

1. La view deve leggere il campo `"titolo"` inviato **nel body** della richiesta (`request.form.get("titolo")`).
2. Se `"titolo"` è assente o vuoto (dopo `.strip()`), interrompi la richiesta con `abort(400)`.
3. Altrimenti crea un nuovo task (aggiungendolo alla lista `TASKS` in memoria con un nuovo `id` progressivo) e restituisci:
   - un body JSON con `jsonify({"messaggio": "Task creato", "id": nuovo_id, "titolo": titolo})`;
   - lo status code **`201`** (`201 Created`);
   - l'header **`Location`** impostato dinamicamente con `url_for("dettaglio_task", id=nuovo_id)` (aggiungendo anche una semplice route `/task/<int:id>`).
4. Verifica con `curl -i -X POST`: una chiamata senza dati (`400 Bad Request`) e una chiamata con `-d "titolo=Comprare il caffè"` (`201 Created` e header `Location`).

*Indizio 1*: `jsonify(...)` restituisce un oggetto `Response`, quindi puoi impostare `resp.status_code = 201` e `resp.headers["Location"] = ...` (oppure restituire `jsonify(...), 201, {"Location": ...}`).  
*Indizio 2*: i dati inviati con `curl -d "titolo=..."` finiscono in `request.form`, non in `request.args`.

[Vai alla soluzione](soluzioni.md#soluzione-2)

---

## Esercizio 3
**Endpoint JSON `/info` con header `Cache-Control` e preferenza in un cookie**

Nella tua app `todolist`:
1. Crea una route `/info` che restituisca in formato **JSON** (`jsonify`) il nome dell'app, la versione e l'eventuale valore del cookie `"filtro_preferito"` (se non c'è, `"tutti"`).
2. Sulla risposta di `/info`, imposta l'header **`Cache-Control: no-store`** e un header personalizzato **`X-App: TodoList`**.
3. Crea due route per gestire il cookie:
   - `/preferenza`: legge `?filtro=...` dalla query string (default `"tutti"`), crea una `Response` con `make_response(...)`, imposta il cookie `"filtro_preferito"` con `set_cookie(...)` e restituisce conferma HTML.
   - `/info` leggerà automaticamente quel cookie nelle richieste successive!
4. Verifica tutto con `curl -i -c cookies.txt` e `curl -i -b cookies.txt`.

*Indizio*: controlla nella risposta di `curl -i` su `/preferenza` l'header `Set-Cookie`, e nella seconda chiamata su `/info` che il campo JSON rifletta il valore del cookie appena salvato.

[Vai alla soluzione](soluzioni.md#soluzione-3)

---

## Esercizio 4
**Riepilogo con refactoring: prevedere gli errori e correggere una view fragile**

Leggi il file `app_fragile.py` qui sotto **prima di eseguirlo**:

```python
# File di partenza con tre errori concettuali: app_fragile.py
from flask import Flask, request

app = Flask(__name__)

# Errore 1 (concettuale): accesso a request fuori dal contesto di richiesta?
# Controlla tutte le righe del file!
@app.route("/saluta")
def saluta():
    # Errore A: usa [] invece di .get()
    nome = request.args["nome"]
    return f"<h1>Ciao, {nome}</h1>"


@app.route("/api/stato")
def stato():
    # Errore B: restituisce JSON come stringa Python -> Content-Type sbagliato!
    return '{"app": "Todo List", "attiva": true}'


@app.route("/tema")
def imposta_tema():
    # Errore C: legge dal posto sbagliato se il parametro arriva via query string (?tema=scuro)
    tema = request.form.get("tema", "chiaro")
    # Errore D: non imposta realmente nessun header Set-Cookie!
    return f"Tema scelto: {tema}"
```

1. **Prevedi** prima di eseguire:
   - Cosa restituisce `curl -i http://127.0.0.1:5000/saluta` (senza `?nome=...`)?
   - Quale `Content-Type` compare su `curl -i http://127.0.0.1:5000/api/stato`?
   - Visitando `GET /tema?tema=scuro`, cosa vale `tema` e perché il browser non salva nessun cookie?
2. **Rifattorizza** il file risolvendo tutti e quattro i problemi (`request.args.get`, `jsonify` + `Cache-Control: no-store`, `request.args.get("tema", "chiaro")`, e `make_response(...).set_cookie("tema", tema)`), aggiungendo anche una route `/profilo` che legge sia il cookie `"tema"` sia l'header `"User-Agent"` e li mostra insieme.

*Indizio*: per verificare i cookie salvati e letti tra `/tema?tema=scuro` e `/profilo`, usa `curl -i -c cookies.txt` e poi `curl -i -b cookies.txt`.

[Vai alla soluzione](soluzioni.md#soluzione-4)
