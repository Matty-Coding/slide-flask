# Request e Response in dettaglio

## Introduzione

Nel capitolo precedente abbiamo imparato a collegare ogni URL alla funzione Python giusta. Finora, però, le nostre view leggevano solo i valori fissi o quelli dentro il percorso dell'URL (come `<int:id>`), e rispondevano quasi sempre con una semplice stringa HTML. In una Todo List reale serve molto di più: leggere parametri opzionali dopo il `?` (ad esempio per filtrare i task), ispezionare gli header, rispondere in formato **JSON**, impostare **status code** e **cookie**, e capire perché ogni view restituisce sempre e comunque un oggetto **`Response`**.

---

## Richiamo dai capitoli precedenti

- **Capitolo 1**: una richiesta HTTP è composta da metodo, URL (eventualmente con *query string* `?chiave=valore`), header e body; la risposta HTTP è composta da status code, header (es. `Content-Type`, `Location`, `Set-Cookie`) e body.
- **Capitolo 4**: il routing abbina un URL e un metodo HTTP a una view function; `url_for` genera gli URL dagli endpoint e `redirect`/`abort` gestiscono redirezioni ed errori.

---

## 1. L'oggetto `request` (e perché è un "proxy di contesto")

Per leggere qualsiasi dettaglio della richiesta HTTP arrivata al server, in Flask si importa un solo oggetto:

```python
# Importa l'oggetto globale 'request' dal pacchetto flask
from flask import request
```

### Perché `request` è un "proxy di contesto"?
A prima vista sembra strano: in un programma Python normale, una variabile importata all'inizio del file è condivisa da tutto il codice. Se due utenti (Mario e Anna) visitano la nostra Todo List nello **stesso identico istante**, come fa `request` a non mescolare i dati di Mario con quelli di Anna?

In Flask, `request` **non è un semplice oggetto fisso**, ma un **proxy di contesto** (*context local*): funziona come un centralino intelligente che, ogni volta che lo interroghi dentro una view, **inoltra automaticamente la lettura alla richiesta HTTP corrente** in esecuzione su quel thread o task.

Da questo meccanismo deriva una regola d'oro: **`request` esiste solo mentre Flask sta gestendo una richiesta HTTP**. Se provi a leggere `request.method` a livello di modulo (fuori da qualsiasi view, all'avvio del file), Flask non ha alcuna richiesta attiva e solleva **`RuntimeError: Working outside of request context.`**

### Attributi principali di `request`

| Attributo | Tipo | Cosa contiene | Esempio d'uso |
|---|---|---|---|
| `request.method` | `str` | Il metodo HTTP usato (`"GET"`, `"POST"`, ecc.) | Distinguere lettura (`GET`) da invio dati (`POST`) |
| `request.path` | `str` | Il percorso dell'URL senza dominio né query string | `"/saluta"` da `http://127.0.0.1:5000/saluta?nome=Mario` |
| `request.args` | `ImmutableMultiDict` | Coppie chiave-valore della **query string** (dopo il `?`) | `request.args.get("nome")` |
| `request.form` | `ImmutableMultiDict` | Dati inviati nel **body** di un form HTML (`POST`) | `request.form.get("titolo")` |
| `request.headers` | `EnvironHeaders` | Gli header HTTP inviati dal client (tipo dizionario, case-insensitive) | `request.headers.get("User-Agent")` |
| `request.cookies` | `ImmutableDict` | I cookie inviati dal browser nella richiesta | `request.cookies.get("filtro")` |
| `request.json` | `dict` / `list` / `None` | Il body già decodificato se `Content-Type` è `application/json` | Dati ricevuti da un'API (Cap. 14) |

```python
# File: app.py — stampa nel terminale gli attributi principali di request
from flask import Flask, request

app = Flask(__name__)


@app.route("/ispeziona", methods=["GET", "POST"])
def ispeziona():
    # Stampa nel terminale del server i dati della richiesta corrente
    print("Metodo:", request.method)
    print("Path:", request.path)
    print("Query string (args):", request.args)
    print("Form body (form):", request.form)
    print("User-Agent:", request.headers.get("User-Agent"))
    return f"<p>Ispezionata richiesta {request.method} su {request.path}</p>"
```

### Differenza tra `request.args` (URL) e `request.form` (body)
Un dubbio molto frequente riguarda dove finiscono i dati inviati dal client:
- Se i dati viaggiano **nell'URL dopo il `?`** (es. `/saluta?nome=Mario`), Flask li mette in **`request.args`**.
- Se i dati viaggiano **nel body HTTP** (es. inviando un form `POST` o `curl -d "nome=Mario"`), Flask li mette in **`request.form`**.


```bash
# 1. Dati nella query string dell'URL -> finiscono in request.args
curl -i "http://127.0.0.1:5000/ispeziona?nome=Mario"

# 2. Dati nel body di una richiesta POST (-d) -> finiscono in request.form
curl -i -X POST -d "nome=Mario" http://127.0.0.1:5000/ispeziona
```

### Domanda 1
Che cosa succede se scrivi `print(request.method)` alla riga 4 di `app.py` (subito dopo `app = Flask(__name__)`, fuori da qualsiasi funzione decorata con `@app.route`)? Perché?

[Vai alla risposta](risposte.md#risposta-1)

---

## 2. Query string e `request.args.get` con valore di default e tipo

La **query string** è la parte facoltativa di un URL che segue il punto interrogativo `?`, composta da coppie `chiave=valore` separate da `&` (es. `/tasks?stato=attivi&limite=5`). È ideale per **filtri, ricerche e opzioni di visualizzazione** nella nostra Todo List.

In Flask, `request.args` si comporta come un dizionario in sola lettura (`ImmutableMultiDict`), ma c'è una differenza fondamentale tra usare le **parentesi quadre** e il metodo **`.get()`**:

1. **`request.args["nome"]` (accesso diretto, rischioso)**:
   - Se `nome` è presente (`?nome=Mario`), restituisce `"Mario"`.
   - Se `nome` **manca** (`/saluta` senza `?nome=...`), solleva un'eccezione speciale di Werkzeug (`BadRequestKeyError`, sottoclasse di `KeyError`) che Flask traduce automaticamente in una risposta **`400 Bad Request`**!
2. **`request.args.get("nome", default="Ospite", type=str)` (accesso sicuro)**:
   - Se `nome` manca, **non genera errori**: restituisce il valore di `default` (che è `None` se non lo specifichi).
   - Se specifichi `type=int` (o `float`), Flask prova a convertire la stringa letta dall'URL nel tipo richiesto; **se la conversione fallisce** (es. `?limite=ciao`), invece di crashare restituisce silenziosamente il `default`!

### Dalla query string al valore letto nella view

Esempio: `GET /saluta?nome=Mario&ripetizioni=2`

1. Il browser invia la richiesta con l'URL completo
2. Il server divide l'URL al primo `?`: a sinistra il **path** (`/saluta`), a destra la **query string** (`nome=Mario&ripetizioni=2`)
3. Il **routing usa solo il path**: trova la funzione `saluta()`. La query string non c'entra con la scelta della funzione
4. Quando la view legge `request.args`, la query string viene scomposta: prima in coppie con `&`, poi in chiave e valore con `=`
5. Il risultato è un dizionario in sola lettura: `{"nome": "Mario", "ripetizioni": "2"}`. **Tutti i valori sono stringhe**, anche `"2"`
6. `.get("nome", default="Ospite")` restituisce `"Mario"`
7. `.get("ripetizioni", default=1, type=int)` esegue `int("2")` e restituisce `2`

**Cosa restituisce `.get` nei vari casi**

| URL | `nome` | `ripetizioni` |
|---|---|---|
| `/saluta?nome=Mario&ripetizioni=2` | `"Mario"` | `2` |
| `/saluta?nome=Mario` | `"Mario"` | `1` (assente: default) |
| `/saluta` | `"Ospite"` | `1` |
| `/saluta?ripetizioni=ciao` | `"Ospite"` | `1` (conversione fallita: default) |
| `/saluta?nome=` | `""` (vuota, **non** il default) | `1` |

L'ultima riga è la trappola più comune: se la chiave c'è ma il valore è vuoto, `.get` restituisce la stringa vuota, non il default.

```python
# File: app.py — esempio guida /saluta?nome=Mario con request.args.get
from flask import Flask, request

app = Flask(__name__)


@app.route("/saluta")
def saluta():
    nome = request.args.get("nome", default="Ospite")
    ripetizioni = request.args.get("ripetizioni", default=1, type=int)
    messaggio = f"Ciao, {nome}! " * ripetizioni
    return f"<h1>{messaggio}</h1>"
```

Proviamo cosa accade invece quando usiamo le parentesi quadre senza controllare l'assenza del parametro:

```python
# File: app.py — accesso diretto con [] che provoca 400 Bad Request se 'nome' manca
from flask import Flask, request

app = Flask(__name__)


@app.route("/saluta-rigido")
def saluta_rigido():
    # ATTENZIONE: se ?nome=... manca, Flask risponde automaticamente 400 Bad Request
    nome = request.args["nome"]
    return f"<h1>Ciao, {nome}!</h1>"
```

```bash
# Funziona (200 OK): il parametro 'nome' è presente
curl -i "http://127.0.0.1:5000/saluta-rigido?nome=Mario"

# Errore 400 Bad Request: il parametro 'nome' manca
curl -i http://127.0.0.1:5000/saluta-rigido
```

### Domanda 2
Nella route `/tasks` hai scritto `limite = request.args.get("limite", default=10, type=int)`. Che valore e che tipo avrà `limite` se un utente visita `/tasks?limite=5`, `/tasks` e `/tasks?limite=tutti`?

[Vai alla risposta](risposte.md#risposta-2)

---

## 3. Cosa può restituire una *view*: sempre una `Response`

Nel Capitolo 3 abbiamo visto che restituire una stringa produce una risposta HTTP completa. Ma la stringa è solo una delle quattro forme accettate da Flask!

Quando la tua view termina con `return valore`, Flask passa sempre `valore` al metodo interno `app.make_response()` (documentato in *About Responses* nella documentazione ufficiale), che lo converte in un oggetto **`flask.Response`**:

| Cosa restituisce la view | Come lo converte Flask | Quando usarlo |
|---|---|---|
| **Stringa (`str`)** | `Response(stringa, status=200, mimetype="text/html")` | Pagine HTML semplici |
| **Dizionario o lista (`dict` / `list`)** | Serializzato in JSON con `Content-Type: application/json` e status `200` | Risposte API JSON rapide |
| **Tupla `(response, status)` o `(response, status, headers)`** (o `(response, headers)`) | Imposta esplicitamente status code e/o dizionario di header aggiuntivi | Cambiare status (`201`, `404`) o aggiungere un header velocemente |
| **Oggetto `Response`** (creato con `Response(...)` o `make_response(...)`) | Restituito direttamente così com'è | Quando devi manipolare cookie, header o streaming prima di rispondere |


```python
# File: app.py — quattro view con valori di ritorno diversi, tutti trasformati in Response
from flask import Flask, Response, jsonify, make_response

app = Flask(__name__)


# 1. Stringa semplice -> Response 200 OK con text/html
@app.route("/stringa")
def stringa():
    return "<h1>Risposta da stringa</h1>"


# 2. Tupla (body, status, headers) -> personalizza status e header in una riga
@app.route("/tupla")
def tupla():
    return "Creato nuovo task", 201, {"Content-Type": "text/plain; charset=utf-8"}


# 3. Oggetto Response creato con make_response() per aggiungere header comodamente
@app.route("/response-object")
def response_object():
    response = make_response("<h1>Creato con make_response</h1>", 200)
    response.headers["X-Todo-App"] = "v1"
    return response


# 4. jsonify() -> restituisce una Response con Content-Type: application/json
@app.route("/json-response")
def json_response():
    return jsonify({"app": "Todo List", "stato": "ok"})
```

---

## 4. Impostare status code e header (`Content-Type`, `Cache-Control`, `Location`)

Spesso restituire sempre `200 OK` e `text/html` non basta:
- Quando crei una nuova risorsa (es. un nuovo task), lo standard HTTP prevede **`201 Created`** e l'header **`Location`** che indica l'URL della risorsa appena creata.
- Quando restituisci dati dinamici che non devono mai restare salvati in cache dal browser, aggiungi l'header **`Cache-Control: no-store`**.
- Quando restituisci testo semplice o CSV anziché HTML, cambi **`Content-Type`**.

Ecco i due modi principali per farlo, usando la tupla o `make_response`:

| Strumento | Parametri / Attributi | Esempio | Documentazione |
|---|---|---|---|
| Tupla di ritorno | `(body, status, headers_dict)` | `return "", 201, {"Location": "/task/1"}` | [Flask — About Responses](https://flask.palletsprojects.com/en/stable/quickstart/#about-responses) |
| `make_response(*args)` | Converte il valore in `Response` modificabile (`resp.status_code`, `resp.headers[...]`) | `resp = make_response("ok"); resp.headers["Cache-Control"] = "no-store"` | [Flask API — `make_response`](https://flask.palletsprojects.com/en/stable/api/#flask.make_response) |


```python
# File: app.py — risposta 201 Created con header Location tramite tupla
from flask import Flask

app = Flask(__name__)


@app.route("/task", methods=["POST"])
def crea_demo():
    # Body vuoto '', status code 201 Created, header Location verso il nuovo task
    return "", 201, {"Location": "/task/1"}
```

```bash
# Verifica status 201 CREATED e header Location: /task/1
curl -i -X POST http://127.0.0.1:5000/task/crea-demo
```

---

## 5. Restituire JSON con `jsonify` e differenza rispetto a una stringa

Quando la nostra Todo List dovrà scambiare dati con un'altra applicazione o con JavaScript (lo faremo a fondo nel Capitolo 14), non serve HTML ma **JSON** (*JavaScript Object Notation*).

Potresti essere tentato di scrivere:
```python
# MODO SBAGLIATO: sembra JSON, ma per il browser e i client è HTML!
return '{"nome": "Todo List"}'
```
Perché è sbagliato? Perché stai restituendo una **stringa** Python: Flask imposterà comunque **`Content-Type: text/html; charset=utf-8`** e non gestirà automaticamente l'escape o la serializzazione di strutture Python complesse.

La funzione ufficiale di Flask è **`jsonify()`**:
- Serializza dizionari o liste Python in una stringa JSON valida.
- Imposta automaticamente l'header **`Content-Type: application/json`**.
- Restituisce un oggetto `Response` pronto, su cui puoi anche aggiungere header personalizzati!

*(Nota: nelle versioni recenti di Flask, se restituisci direttamente un `dict` o una `list` dalla view, Flask chiama `jsonify()` in automatico; usare `jsonify(...)` esplicitamente resta utilissimo quando vuoi passare argomenti chiave o modificare subito l'oggetto `Response` con `.headers`).*

```python
# File: app.py — confronto tra risposta HTML e risposta JSON con header personalizzato (/info)
from flask import Flask, jsonify

app = Flask(__name__)


# Versione HTML (Content-Type: text/html; charset=utf-8)
@app.route("/info-html")
def info_html():
    return "<h1>Todo List</h1><p>Versione: 1.0</p>"


# Esempio guida: /info in JSON con header personalizzato (Content-Type: application/json)
@app.route("/info")
def info():
    # jsonify crea un oggetto Response con Content-Type: application/json
    risposta = jsonify({"nome": "Todo List", "versione": "1.0", "task_totali": 3})
    # Aggiungiamo header personalizzati sull'oggetto Response appena creato
    risposta.headers["X-App-Nome"] = "Todolist-Corso"
    risposta.headers["Cache-Control"] = "no-store"
    return risposta
```

```bash
# Controlla Content-Type: application/json e gli header X-App-Nome e Cache-Control
curl -i http://127.0.0.1:5000/info
```

### Domanda 3
Qual è la differenza negli header HTTP tra `return '{"nome": "Todo List"}'` e `return jsonify({"nome": "Todo List"})`?

[Vai alla risposta](risposte.md#risposta-3)

---

## 6. Impostare e leggere un cookie semplice

Nel Capitolo 1 abbiamo visto che HTTP è **stateless** (senza memoria): ogni richiesta è indipendente dalla precedente. I **cookie** sono piccoli file/coppie testo salvate dal browser che viaggiano avanti e indietro negli header HTTP per ricordare piccole informazioni tra una visita e l'altra (ad esempio il filtro scelto dall'utente nella Todo List).

Il ciclo di un cookie ha sempre **due fasi**:
1. **Impostare il cookie (dal server al client)**: sulla `Response` creata con `make_response(...)`, chiamiamo `resp.set_cookie("chiave", "valore")`. Flask aggiunge alla risposta l'header **`Set-Cookie: chiave=valore; Path=/`**.
2. **Leggere il cookie (dal client al server)**: nelle richieste successive, il browser allega automaticamente l'header **`Cookie: chiave=valore`**, e dentro Flask lo leggiamo con **`request.cookies.get("chiave")`**.

| Operazione | Metodo / Attributo | Effetto HTTP | Documentazione |
|---|---|---|---|
| Scrivere un cookie | `resp.set_cookie(key, value, max_age=None)` | Aggiunge header `Set-Cookie` alla `Response` | [Flask API — `Response.set_cookie`](https://flask.palletsprojects.com/en/stable/api/#flask.Response.set_cookie) |
| Leggere un cookie | `request.cookies.get(key, default)` | Legge l'header `Cookie` inviato dal browser | [Flask API — `Request.cookies`](https://flask.palletsprojects.com/en/stable/api/#flask.Request.cookies) |

```python
# File: app.py — impostare e rileggere un cookie semplice
from flask import Flask, make_response, request

app = Flask(__name__)


# 1. Imposta il cookie 'utente' sul browser del client
@app.route("/imposta-cookie")
def imposta_cookie():
    # Creiamo prima l'oggetto Response con make_response
    resp = make_response("<h1>Cookie 'utente' salvato nel browser!</h1>")
    # Aggiungiamo l'header Set-Cookie (max_age=3600 significa durata di 1 ora)
    resp.set_cookie("utente", "Mario", max_age=3600)
    return resp


# 2. Rilegge il cookie nelle richieste successive tramite request.cookies
@app.route("/leggi-cookie")
def leggi_cookie():
    # Se il cookie non è presente, get() restituisce "Ospite"
    utente = request.cookies.get("utente", "Ospite")
    return f"<h1>Bentornato, {utente}!</h1>"
```

Puoi testare il ciclo completo anche da terminale con `curl` salvando i cookie in un file temporaneo (`-c`) e inviandoli nella chiamata seguente (`-b`):

```bash
# Passo 1: salva il cookie ricevuto in cookies.txt e osserva l'header Set-Cookie
curl -i -c cookies.txt http://127.0.0.1:5000/imposta-cookie

# Passo 2: invia il cookie salvato in cookies.txt alla route /leggi-cookie
curl -i -b cookies.txt http://127.0.0.1:5000/leggi-cookie
```

> **Avvertenza importante**: i cookie normali impostati con `set_cookie` sono testo visibile e **modificabile dall'utente** nei DevTools! Non salvarci mai password o dati sensibili: nel **Capitolo 8** vedremo le `session` di Flask, che firmano crittograficamente i cookie grazie a *ItsDangerous*.

### Domanda 4
Perché per impostare un cookie dobbiamo prima chiamare `make_response(...)` invece di restituire subito una stringa come `return "<h1>Ciao</h1>"`?

[Vai alla risposta](risposte.md#risposta-4)

---

## 7. Anticipo concettuale: perché HTML dentro stringhe Python non scala

Finora abbiamo costruito tutte le pagine della Todo List scrivendo tag HTML dentro stringhe Python: `return f"<h1>Task #{id}</h1>"`.

Per una riga o due funziona. Ma prova a immaginare la pagina vera della Todo List con intestazione `<head>`, menu di navigazione, elenco di 20 task generati con un ciclo `for`, pulsanti e stili CSS:


```python
# Esempio di cosa NON vogliamo fare quando l'app cresce: HTML concatenato in Python
from flask import Flask

app = Flask(__name__)


@app.route("/tasks-brutto")
def tasks_brutto():
    tasks = ["Studiare Flask", "Scrivere i template", "Provare i form"]
    # Mescolare logica Python e tag HTML diventa subito illeggibile e fragile
    html = "<!doctype html><html><head><title>Todo</title></head><body>"
    html += "<h1>I miei task</h1><ul>"
    for t in tasks:
        # Se 't' arrivasse da un utente e contenesse <script>, avremmo un rischio XSS!
        html += f"<li>{t}</li>"
    html += "</ul></body></html>"
    return html
```

Questo approccio ha **tre gravi limiti**:
1. **Mescola logica e presentazione**: chi cura l'HTML deve mettere le mani dentro il codice Python delle view (e viceversa).
2. **È soggetto a errori**: niente evidenziazione della sintassi HTML nell'editor, facile dimenticare virgolette o tag di chiusura.
3. **È insicuro (rischio XSS)**: concatenare stringhe Python come `f"<li>{input_utente}</li>"` senza *escape* permette a un malintenzionato di iniettare codice `<script>...</script>` nella pagina.

Per risolvere tutti e tre i problemi alla radice, nel **Capitolo 6** separeremo il codice Python dai file `.html` usando il motore di template **Jinja2**.

---

## Riepilogo

1. **`request`** è un *proxy di contesto*: rappresenta sempre la richiesta HTTP corrente ed è accessibile **solo** durante l'esecuzione di una richiesta.
2. Gli attributi chiave di `request` sono `method`, `path`, `args` (query string), `form` (body di form `POST`), `headers`, `cookies` e `json`.
3. Per leggere la query string in modo sicuro si usa **`request.args.get("chiave", default=..., type=...)`**; l'accesso diretto `request.args["chiave"]` genera **`400 Bad Request`** se la chiave manca.
4. Ogni view restituisce alla fine un oggetto **`Response`**: stringhe, dizionari e tuple `(body, status, headers)` vengono convertiti automaticamente da `make_response()`.
5. **`jsonify(...)`** serializza dati Python in JSON impostando automaticamente **`Content-Type: application/json`**.
6. I cookie semplici si impostano sulla `Response` con **`resp.set_cookie(...)`** (header `Set-Cookie`) e si rileggono con **`request.cookies.get(...)`** (header `Cookie`).
7. Scrivere lunghe pagine HTML dentro stringhe Python non scala ed espone a errori e rischi XSS: servono i template.

### Domanda 5
Devi creare nella Todo List una route `POST /tasks` che legge il campo `"titolo"` inviato da un form (nel body), restituisce status `201 Created`, header `Location: /tasks/1` e un corpo JSON `{"creato": True, "titolo": ...}`. Quale attributo di `request` usi per leggere `"titolo"` e come costruisci la risposta JSON con status `201` e header `Location`?

[Vai alla risposta](risposte.md#risposta-5)

---

## Errori comuni

### 1. Accedere a `request` fuori da una richiesta
- **Sintomo**: all'avvio di Python o Flask compare **`RuntimeError: Working outside of request context.`**
- **Causato da**: hai scritto `request.args`, `request.method` o `url_for(...)` a livello globale del file (fuori da una view function) oppure in una funzione di supporto chiamata all'importazione.
- **Correzione**: sposta ogni lettura di `request` **dentro** la view function (che viene eseguita solo quando arriva una richiesta HTTP).
- **Come riconoscerlo in futuro**: ogni volta che leggi `Working outside of request context`, controlla la riga indicata nel traceback: stai usando `request` mentre nessuna richiesta è attiva.

### 2. Usare `request.args['x']` senza gestire l'assenza
- **Sintomo**: visitando l'URL senza quel parametro dopo il `?`, il client riceve **`400 Bad Request`** invece della pagina attesa.
- **Causato da**: `request.args['x']` richiede che la chiave `'x'` esista obbligatoriamente; se manca, Werkzeug solleva `BadRequestKeyError` e restituisce `400`.
- **Correzione**: usa `request.args.get('x', default=...)` per i parametri opzionali, oppure verifica esplicitamente `if 'x' not in request.args: abort(400)` se vuoi che sia obbligatorio in modo esplicito e leggibile.
- **Come riconoscerlo in futuro**: uno status `400` inatteso su una `GET` con parametri mancanti indica quasi sempre una lettura con `request.args[...]` invece di `.get(...)`.

### 3. Confondere `request.args` (query string) e `request.form` (body)
- **Sintomo**: invii dati con `POST` nel body (es. `curl -d "titolo=Spesa"`), ma `request.args.get("titolo")` restituisce sempre `None` (o viceversa, passi `?titolo=Spesa` nell'URL ma `request.form.get("titolo")` è `None`).
- **Causato da**: `args` legge **solo** ciò che sta nell'URL dopo il `?`; `form` legge **solo** i campi form inviati nel body della richiesta.
- **Correzione**: usa `request.args` per i parametri di filtro/ricerca nell'URL e `request.form` per i dati inviati nel body di un form `POST`.
- **Come riconoscerlo in futuro**: stampa temporaneamente `print("args:", request.args, "form:", request.form)` per vedere subito dove sono arrivati i dati.

---

## Per approfondire

- [Documentazione ufficiale di Flask — Quickstart: Accessing Request Data, About Responses, Cookies](https://flask.palletsprojects.com/en/stable/quickstart/#accessing-request-data)
- [Documentazione ufficiale di Flask — API: `request`, `Response`, `make_response`, `jsonify`](https://flask.palletsprojects.com/en/stable/api/#incoming-request-data)
- [Documentazione ufficiale di Flask — The Request Context](https://flask.palletsprojects.com/en/stable/reqcontext/)
- [Documentazione ufficiale di Werkzeug — HTTP Data Structures (`MultiDict`, `Headers`)](https://werkzeug.palletsprojects.com/en/stable/datastructures/)

---

## Cosa fare ora? 
- **Esercizi:** [Esercizi](esercizi.md)
- [Template con Jinja2](../6_template_jinja/teoria.md)
