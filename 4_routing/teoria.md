# Routing: da URL a funzione

## Introduzione

Nel capitolo precedente abbiamo avviato la nostra prima app Flask con una sola route su `'/'`. Una applicazione reale, però, ha bisogno di molte pagine diverse In questo capitolo impariamo cos'è il **routing**, come Flask confronta gli URL con le regole registrate, come estrarre parti variabili dall'indirizzo, come limitare i metodi HTTP e come generare link e reindirizzamenti senza mai scrivere URL a mano.

---

## Richiamo dal capitolo precedente

- **Capitolo 3**: `@app.route("/")` è un decoratore che associa un percorso URL a una *view function* dentro `app.url_map`. Quando arriva una richiesta, Flask cerca la regola corrispondente, esegue la funzione e converte il valore restituito in una `Response` HTTP. Se nessuna regola corrisponde, restituisce `404 Not Found`.

---

## 1. Cos'è il *routing* e la mappa delle regole (`app.url_map`)

Il **routing** (instradamento) è il meccanismo con cui un framework web legge l'**URL** richiesto dal client e decide **quale funzione Python eseguire**.

Finché avevamo una sola route (`'/'`), non ci serviva scegliere. Appena aggiungiamo più pagine alla nostra **Todo List** — ad esempio `/`, `/about` e `/task/1` — Flask deve mantenere un elenco ordinato di tutte le associazioni tra indirizzi e funzioni. Questo registro interno si chiama **`app.url_map`** (gestito da Werkzeug).

Quando arriva una richiesta HTTP, Flask confronta il percorso richiesto con le regole presenti in `app.url_map`:
- Se trova una corrispondenza, chiama la funzione associata (l'*endpoint*).
- Se scorre tutta la mappa senza trovare corrispondenze, risponde automaticamente con **`404 Not Found`**.

```python
# File: app.py — tre route di base per la Todo List
from flask import Flask

app = Flask(__name__)


# Regola 1: pagina principale
@app.route("/")
def index():
    return "<h1>Todo List — Home</h1>"


# Regola 2: pagina informativa
@app.route("/about")
def about():
    return "<h1>Informazioni sul progetto Todo List</h1>"


# Regola 3: dettaglio di un task identificato da un numero intero
@app.route("/task/<int:id>")
def task(id):
    return f"<h1>Dettaglio del task #{id}</h1>"
```

```bash
# Richiesta a un percorso che non esiste in app.url_map: Flask risponde 404 Not Found
curl -i http://127.0.0.1:5000/inesistente
```

---

## 2. Più route e *trailing slash* (`/about` vs `/about/`)

Un dettaglio che sorprende spesso all'inizio riguarda lo **slash finale** (detto *trailing slash*), cioè la differenza tra scrivere `@app.route("/about")` e `@app.route("/about/")`.

Flask segue le regole di URL canonici di Werkzeug (documentate nella sezione *Unique URLs / Redirection Behavior* della documentazione ufficiale):

1. **Route definita CON lo slash finale (`@app.route("/about/")`)**:
   - Assomiglia a una cartella nel filesystem.
   - Se il client chiede `/about/` → risponde `200 OK`.
   - Se il client chiede `/about` (senza slash) → Flask risponde con un **redirect** (`308 Permanent Redirect` nelle versioni recenti di Werkzeug/Flask) verso `/about/`, così l'URL resta unico e canonico per i motori di ricerca.
2. **Route definita SENZA lo slash finale (`@app.route("/about")`)**:
   - Assomiglia al percorso di un singolo file.
   - Se il client chiede `/about` → risponde `200 OK`.
   - Se il client chiede `/about/` (con lo slash finale) → Flask **non fa redirect** e restituisce **`404 Not Found`**.


```python
# File: app.py — confronto tra route senza slash e route con slash finale
from flask import Flask

app = Flask(__name__)


# Definita SENZA slash: /contatti -> 200 OK, mentre /contatti/ -> 404 Not Found
@app.route("/contatti")
def contatti():
    return "<h1>Contatti</h1>"


# Definita CON slash: /about/ -> 200 OK, mentre /about -> redirect verso /about/
@app.route("/about/")
def about():
    return "<h1>About Todo List</h1>"
```

Puoi verificare la differenza direttamente con `curl -i`:

```bash
# 1. /about senza slash verso una route definita con '/about/': restituisce un redirect (Location: .../about/)
curl -i http://127.0.0.1:5000/about

# 2. /contatti/ con lo slash verso una route definita come '/contatti': restituisce 404 Not Found
curl -i http://127.0.0.1:5000/contatti/
```

### Domanda 1
Hai registrato `@app.route("/progetto")`. Un utente digita `http://127.0.0.1:5000/progetto/` nel browser. Cosa risponde Flask? E cosa cambia se invece la route fosse stata registrata come `@app.route("/progetto/")` e l'utente visitasse `/progetto`?

[Vai alla risposta](risposte.md#risposta-1)

---

## 3. Variabili nell'URL e *converter*

Nella nostra Todo List non possiamo scrivere a mano una route `@app.route("/task/1")`, `@app.route("/task/2")`, `@app.route("/task/3")` per ogni attività creata! Serve una parte **dinamica** nell'URL.

In Flask si inseriscono parti variabili racchiudendole tra parentesi angolari `<nome_variabile>`, opzionalmente precedute da un **converter** nella forma `<converter:nome_variabile>`.

Il **converter** ha due compiti fondamentali:
1. **Filtrare**: accetta solo valori che rispettano un certo formato (se non combacia, passa oltre o dà `404`).
2. **Convertire**: trasforma automaticamente il testo dell'URL nel tipo Python corrispondente prima di passarlo alla tua funzione!

Ecco i converter ufficiali integrati in Flask/Werkzeug:

| Converter | Tipo Python ricevuto dalla view | Cosa accetta nell'URL | Esempio di route |
|---|---|---|---|
| `string` *(default)* | `str` | Qualsiasi testo **senza** `/` (è quello usato se scrivi solo `<nome>`) | `@app.route("/utente/<nome>")` |
| `int` | `int` | Numeri interi positivi (zero incluso; niente segno `-` o lettere) | `@app.route("/task/<int:id>")` |
| `float` | `float` | Numeri decimali positivi con il punto (es. `3.14`) | `@app.route("/stima/<float:ore>")` |
| `path` | `str` | Come `string`, ma **accetta anche lo slash `/`** | `@app.route("/file/<path:percorso>")` |
| `uuid` | `uuid.UUID` | Un identificativo UUID standard (es. `550e8400-e29b-41d4-a716-446655440000`) | `@app.route("/condividi/<uuid:codice>")` |

```python
# File: app.py — una route dimostrativa per ciascun converter ufficiale di Flask
from flask import Flask

app = Flask(__name__)


# Converter di default (string -> str): accetta testo senza '/'
@app.route("/utente/<nome>")
def profilo_utente(nome):
    return f"<h1>Task di {nome}</h1>"


# Converter int -> int: accetta solo numeri interi non negativi
@app.route("/task/<int:id>")
def dettaglio_task(id):
    return f"<h1>Task #{id} (tipo: {type(id).__name__})</h1>"


# Converter float -> float: richiede un numero con parte decimale (es. 1.5)
@app.route("/stima/<float:ore>")
def stima_ore(ore):
    return f"<h1>Tempo stimato: {ore} ore (tipo: {type(ore).__name__})</h1>"


# Converter path -> str: accetta anche sottocartelle separate da '/'
@app.route("/allegato/<path:percorso>")
def allegato(percorso):
    return f"<h1>Percorso allegato: {percorso}</h1>"


# Converter uuid -> uuid.UUID: accetta solo stringhe UUID valide
@app.route("/condividi/<uuid:codice>")
def condividi(codice):
    return f"<h1>Lista condivisa con UUID: {codice}</h1>"
```

### Cosa succede con `/task/3` vs `/task/abc`?
Quando la route è `@app.route("/task/<int:id>")`:
- Se chiedi `/task/3`: `"3"` rispetta il formato `int`. Il converter la trasforma nell'intero `3` e chiama `dettaglio_task(id=3)` → **`200 OK`**.
- Se chiedi `/task/abc`: `"abc"` **non** è un intero valido. La regola non combacia e, se non ci sono altre regole compatibili, Flask risponde **`404 Not Found`** prima ancora di chiamare la tua funzione!

```python
# File: app.py — il converter <int:id> garantisce che id arrivi già come int
from flask import Flask

app = Flask(__name__)


@app.route("/task/<int:id>")
def task(id):
    # Qui 'id' è già un intero Python (es. 3), quindi possiamo fare calcoli o confronti numerici
    prossimo = id + 1
    return f"<h1>Task #{id}</h1><p>Prossimo ID: {prossimo}</p>"
```

```bash
# Richiesta valida: '3' viene convertito in int -> 200 OK
curl -i http://127.0.0.1:5000/task/3

# Richiesta non valida per <int:id>: 'abc' non è un intero -> 404 Not Found
curl -i http://127.0.0.1:5000/task/abc
```

---

## 4. Parametri della *view* e corrispondenza con le variabili

Quando definisci una variabile nell'URL, Flask la passa alla view function come **argomento nominale** (*keyword argument*).

Per questo motivo il nome del parametro nella `def` deve corrispondere **esattamente** al nome scritto tra `<...>` nella route:

```python
# CORRETTO: <nome> nella route corrisponde a (nome) nella funzione
@app.route("/utente/<nome>")
def utente(nome):
    return f"<h1>Profilo di {nome}</h1>"


# CORRETTO con più variabili: entrambi i nomi devono corrispondere
@app.route("/utente/<nome>/task/<int:id>")
def task_utente(nome, id):
    return f"<h1>Task #{id} dell'utente {nome}</h1>"
```

Cosa succede se sbagli il nome del parametro (ad esempio `@app.route("/task/<int:id>")` con `def task(task_id):`)? Il codice non dà errore all'avvio, ma appena qualcuno visita `/task/3`, Python solleva un **`TypeError`** (`task() got an unexpected keyword argument 'id'`), generando uno status `500 Internal Server Error`.

### Domanda 2
Scrivi `@app.route("/utente/<username>")` ma definisci `def profilo(nome): return nome`. Cosa accade quando avvii il server e cosa accade quando un client visita `/utente/anna`?

[Vai alla risposta](risposte.md#risposta-2)

---

## 5. Metodi HTTP consentiti: `methods=['GET', 'POST']` ed errore `405`

Dal Capitolo 1 sappiamo che una richiesta HTTP ha sempre un **metodo** (`GET` per leggere, `POST` per inviare/creare dati, `PUT`, `DELETE`, ecc.).

Di default, una route Flask accetta **solo richieste `GET`** (più `HEAD` e `OPTIONS`, gestiti automaticamente da Flask per motivi di standard HTTP).

Se vuoi che una route della Todo List accetti anche `POST` (ad esempio per ricevere i dati di un nuovo task, che approfondiremo nel Capitolo 7), devi dichiararlo esplicitamente con il parametro `methods`:

```python
# File: app.py — specificare i metodi HTTP ammessi su una route
from flask import Flask

app = Flask(__name__)


# Questa route accetta solo GET (comportamento predefinito)
@app.route("/")
def index():
    return "<h1>Elenco Todo List</h1>"


# Questa route accetta sia GET (es. mostra pagina) sia POST (es. ricevi dati)
@app.route("/nuovo-task", methods=["GET", "POST"])
def nuovo_task():
    return "<h1>Gestione nuovo task (GET o POST)</h1>"
```

### Cosa succede se il client usa un metodo non consentito? (`405 Method Not Allowed`)
Se l'URL `'/'` **esiste** in `app.url_map`, ma accetta solo `GET` e un client invia una richiesta `POST` verso `'/'`, Flask **non** restituisce `404` (perché l'URL esiste!). Restituisce invece **`405 Method Not Allowed`**, insieme all'header `Allow` che elenca i metodi permessi.

```bash
# Invia una richiesta POST (-X POST) verso una route che accetta solo GET
curl -i -X POST http://127.0.0.1:5000/
```

---

## 6. `url_for`: perché non scrivere mai gli URL a mano

Immagina di avere decine di link HTML dentro la tua Todo List che puntano a `/task/3` o `/about`. Se un giorno decidi di rinominare `/about` in `/informazioni`, dovresti cercare e sostituire a mano ogni singola stringa `"/about"` in tutto il progetto.

La soluzione ufficiale di Flask è la funzione **`url_for()`**: invece di scrivere l'URL a mano (*hard-coding*), chiedi a Flask di **costruire l'URL partendo dal nome dell'endpoint** (che di default coincide con il nome della view function).

| Funzione | Parametri principali | Valore restituito | Documentazione |
|---|---|---|---|
| `url_for(endpoint, **values)` | `endpoint`: nome della funzione (o endpoint personalizzato); `**values`: valori per le variabili della route (e/o query string) | `str`: l'URL relativo generato dinamicamente | [Flask API — `url_for`](https://flask.palletsprojects.com/en/stable/api/#flask.url_for) |

### Endpoint vs nome della funzione
Ogni regola in `app.url_map` ha un **endpoint** (il suo identificatore logico interno).
- Di default, `endpoint == nome_della_funzione`. Se definisci `def task(id):`, l'endpoint si chiama `"task"`.
- Puoi cambiare il nome dell'endpoint passando `endpoint="dettaglio"` dentro `@app.route(..., endpoint="dettaglio")`, ma nella maggior parte dei casi si usa il nome della funzione.

Nota anche cosa succede ai parametri passati a `url_for`:
- Se il nome corrisponde a una variabile della route (`id=3` per `/task/<int:id>`), viene inserito nel percorso → `"/task/3"`.
- Eventuali argomenti extra che non compaiono nella route vengono aggiunti automaticamente come *query string* (es. `?filtro=attivi`, che vedremo nel Capitolo 5).

### Come `url_for` costruisce l'URL

Il routing e `url_for` sono la stessa tabella (`app.url_map`) letta in **direzioni opposte**:

| | Routing | `url_for` |
|---|---|---|
| Direzione | URL → funzione | funzione (endpoint) → URL |
| Quando | A ogni richiesta, in arrivo | Quando scriviamo noi un link |
| Esempio | `/task/3` → `task(id=3)` | `url_for("task", id=3)` → `/task/3` |

**Cosa succede quando chiami `url_for("task", id=3)`**

1. Flask riceve il nome dell'endpoint (`"task"`) e i valori (`id=3`)
2. Cerca in `app.url_map` la regola che ha quell'endpoint: `/task/<int:id>`
3. Sostituisce la variabile `<int:id>` con il valore `3` → `/task/3`
4. I valori che non compaiono nella regola vengono aggiunti come query string: `url_for("task", id=3, filtro="attivi")` → `/task/3?filtro=attivi`
5. Restituisce l'URL come stringa

**Perché regge ai cambiamenti**: nella tabella il collegamento è tra *regola* ed *endpoint* (il nome della funzione). Se cambi la regola da `/about` a `/chi-siamo`, l'endpoint `about` resta lo stesso e `url_for("about")` restituisce il nuovo URL.

```python
# File: app.py — generazione dinamica degli URL con url_for
from flask import Flask, url_for

app = Flask(__name__)


@app.route("/")
def index():
    # Generiamo i link verso le altre view usando i nomi delle funzioni
    link_about = url_for("about")
    link_task = url_for("task", id=3)
    return (
        "<h1>Todo List</h1>"
        f'<p><a href="{link_about}">About</a> | '
        f'<a href="{link_task}">Vedi Task #3</a></p>'
    )


@app.route("/about")
def about():
    return f'<p>Informazioni</p><a href="{url_for("index")}">Torna alla Home</a>'


@app.route("/task/<int:id>")
def task(id):
    return f"<h1>Task #{id}</h1>"


# Blocco opzionale per testare url_for direttamente da terminale con: python app.py
if __name__ == "__main__":
    # url_for richiede un contesto di richiesta attivo per conoscere host/prefissi
    with app.test_request_context():
        print("URL per index:", url_for("index"))
        print("URL per about:", url_for("about"))
        print("URL per task(id=3):", url_for("task", id=3))
        print("URL con query string:", url_for("task", id=3, filtro="attivi"))
```

Se domani cambi `@app.route("/about")` in `@app.route("/chi-siamo")`, tutti i link generati da `url_for("about")` si aggiorneranno istantaneamente a `"/chi-siamo"` senza toccare nessuna view.

### Domanda 3
Perché nella view `index()` preferiamo scrivere `url_for("task", id=3)` invece di `"/task/3"`? E cosa succede se passi a `url_for` un nome di endpoint che non esiste?

[Vai alla risposta](risposte.md#risposta-3)

---

## 7. `redirect` e codici `301`, `302`, `303`

A volte una route non deve mostrare una pagina propria, ma deve **mandare il browser verso un altro URL**: ad esempio quando rinomini una vecchia pagina, o quando dopo aver completato un'operazione vuoi riportare l'utente sulla home.

Per farlo si usano insieme `redirect()` e `url_for()`:

| Funzione | Parametri | Valore restituito | Documentazione |
|---|---|---|---|
| `redirect(location, code=302)` | `location`: URL di destinazione (di solito da `url_for(...)`); `code`: status code `3xx` | Oggetto `Response` con header `Location` e status code `3xx` | [Flask API — `redirect`](https://flask.palletsprojects.com/en/stable/api/#flask.redirect) |

### Come funziona un redirect (due richieste HTTP)
Un redirect **non** esegue direttamente l'altra funzione Python di nascosto:
1. Il client chiede `/vecchia-home`.
2. Flask risponde con status **`302 Found`** (default di `redirect()`) e un header **`Location: /`**.
3. Il browser riceve il `302`, legge l'header `Location` e fa **automaticamente una seconda richiesta HTTP** (`GET /`) ottenendo finalmente il `200 OK` della nuova pagina.

*(Nota pratica: `curl -i` mostra solo la prima risposta `302` con `Location`; aggiungendo `-L`, cioè `curl -iL`, `curl` segue il redirect proprio come fa il browser).*

### Significato dei codici `301`, `302` e `303`
- **`302 Found`** *(default di `redirect()`)*: reindirizzamento **temporaneo**. Il browser continua ad usare il vecchio URL per visite future.
- **`301 Moved Permanently`**: reindirizzamento **permanente**. Indica a browser e motori di ricerca che la risorsa si è spostata per sempre al nuovo indirizzo (il browser può salvarlo in cache).
- **`303 See Other`**: usato soprattutto **dopo un `POST`** per dire al browser: *"Ho ricevuto i dati, ora vai a leggere la pagina di risultato facendo una `GET` verso questo URL"*.

### Un redirect sono due richieste

1. Il browser invia `GET /vecchia-home`
2. Flask esegue `vecchia_home()`, che restituisce una risposta `302` con l'header `Location: /` (non contiene la pagina)
3. Il browser legge lo status `3xx` e l'header `Location`
4. Il browser invia **da solo** una seconda richiesta: `GET /`
5. Flask esegue `index()` e risponde `200 OK` con l'HTML
6. Il browser mostra la pagina, e nella **barra degli indirizzi ora c'è `/`**, non più `/vecchia-home`

| Richiesta | Cosa invia il browser | Cosa risponde il server |
|---|---|---|
| 1ª | `GET /vecchia-home` | `302` + `Location: /` |
| 2ª | `GET /` | `200 OK` + HTML |

| Codice | Significato | Il browser | Uso tipico |
|---|---|---|---|
| `301` | Spostato per sempre | Può **salvare** il redirect in cache | Pagina rinominata in modo definitivo |
| `302` | Spostato temporaneamente (default) | Non lo ricorda: richiede sempre il vecchio URL | Redirect normale |
| `303` | "Vai a vedere un'altra pagina" | Fa sempre una `GET` sul nuovo URL | Dopo un `POST` (capitolo 7) |

---

**Pericolo**: il `301` viene memorizzato dal browser. Se lo provi e poi lo cambi, il browser continuerà a seguire il vecchio redirect senza chiedere al server. Per i test:

- apri i DevTools (`F12`), scheda **Network**, e spunta **Disable cache**: la cache resta disattivata finché i DevTools sono aperti
- oppure usa `curl` (non ha cache) o una finestra in incognito

---

![flusso redirect](./assets/flusso_redirect.png)

```python
# File: app.py — redirect da una vecchia route alla home tramite url_for
from flask import Flask, redirect, url_for

app = Flask(__name__)


@app.route("/")
def index():
    return "<h1>Home della Todo List</h1>"


# Vecchio percorso: reindirizza verso index() con status 302 (default)
@app.route("/vecchia-home")
def vecchia_home():
    return redirect(url_for("index"))

# Redirect permanente: il codice si passa con il parametro code
@app.route("/vecchia-home-permanente")
def vecchia_home_permanente():
    return redirect(url_for("index"), code=301)
```

```bash
# Osserva lo status 302 FOUND e l'header Location: /
curl -i http://127.0.0.1:5000/vecchia-home

# Osserva lo status 301 MOVED PERMANENTLY e l'header Location: /
curl -i http://127.0.0.1:5000/vecchia-home-permanente

# Con -L, curl segue il redirect ed esegue la seconda richiesta automatica verso /
curl -iL http://127.0.0.1:5000/vecchia-home
```

---

## 8. `abort` e pagine `404` / `403`

Finora abbiamo visto errori `404` generati *automaticamente* da Flask quando l'URL non esiste nella `url_map`. Ma cosa succede se l'URL è sintatticamente valido — ad esempio `/task/999` rispetta `<int:id>` — però **quel task non esiste** nei nostri dati?

Oppure cosa succede se un utente cerca di accedere a una pagina riservata a cui **non ha i permessi**?

In questi casi dobbiamo **interrompere subito** l'esecuzione della view e rispondere con uno status HTTP di errore usando la funzione **`abort()`**:

```python
# File: app.py — usare abort(404) quando un task non esiste e abort(403) per accesso negato
from flask import Flask, abort

app = Flask(__name__)

# Dati fittizi in memoria per la nostra Todo List (li miglioreremo nei prossimi capitoli)
TASKS = {
    1: "Studiare il routing di Flask",
    2: "Provare url_for e redirect",
}


@app.route("/task/<int:id>")
def task(id):
    # Controlliamo se l'id richiesto è presente nei nostri task
    if id not in TASKS:
        # Interrompe subito la view e restituisce 404 Not Found
        abort(404)
    return f"<h1>Task #{id}</h1><p>{TASKS[id]}</p>"


@app.route("/admin")
def admin():
    # Simulazione: accesso non consentito -> 403 Forbidden
    abort(403)
```

> **Nota**: `abort(codice)` solleva internamente un'eccezione HTTP di Werkzeug: tutto il codice che segue `abort(...)` nella view **non viene eseguito**.

### Domanda 4
Nella view `task(id)` definita sopra, cosa risponde Flask a `GET /task/999`? E cosa risponde invece a `GET /task/abc`? La funzione `task()` viene eseguita in entrambi i casi?

[Vai alla risposta](risposte.md#risposta-4)

---

## 9. Più route sulla stessa funzione e valori di default

In Python puoi applicare **più decoratori `@app.route(...)`** uno sopra l'altro sulla stessa funzione. È molto comodo quando vuoi che due URL diversi portino alla stessa view, oppure quando un parametro nell'URL è **opzionale** grazie a un valore di default.

Ecco i due modi ufficiali usati in Flask:

```python
# File: app.py — più route sulla stessa view e valore di default
from flask import Flask

app = Flask(__name__)


# 1. Due percorsi diversi che eseguono la stessa view function
@app.route("/")
@app.route("/home")
def index():
    return "<h1>Home della Todo List</h1>"


# 2. Parametro opzionale usando il dizionario defaults (o valore default nella def)
@app.route("/tasks/", defaults={"pagina": 1})
@app.route("/tasks/pagina/<int:pagina>")
def elenco_tasks(pagina):
    return f"<h1>Elenco Todo List — Pagina {pagina}</h1>"
```

Osserva come funziona l'esempio 2:
- Se visiti `/tasks/`, scatta la prima regola che passa automaticamente `pagina=1` alla funzione `elenco_tasks(pagina)`.
- Se visiti `/tasks/pagina/2`, scatta la seconda regola che estrae `2` come `int` e passa `pagina=2`.

*(Equivalente molto leggibile: `@app.route("/tasks/")` + `@app.route("/tasks/pagina/<int:pagina>")` con `def elenco_tasks(pagina=1):`, ma `defaults={...}` rende esplicito il valore nella regola stessa di `url_map`).*

---

## 10. Ordine, conflitti tra regole e comando `flask routes`

Immagina di avere nella stessa app queste due route:
- `/utente/admin` (una pagina fissa speciale per l'amministratore)
- `/utente/<nome>` (la pagina generica per qualsiasi utente)

Cosa succede quando qualcuno visita `/utente/admin`? Vince `/utente/admin` o `/utente/<nome>`?

Werkzeug non sceglie semplicemente "a caso": ordina internamente le regole in `app.url_map` dalla **più specifica (statica)** alla **più generica (con variabili)**. Quindi `/utente/admin` (parte fissa) ha la precedenza rispetto a `/utente/<nome>`.

Tuttavia, **quando due regole hanno la stessa specificità** — ad esempio `/item/<int:id>` e `/item/<string:codice>`, oppure due regole identiche su funzioni diverse — **conta l'ordine di definizione** nel file (vince la prima registrata) o si possono creare ambiguità difficili da individuare a occhio.

Per ispezionare in qualsiasi momento **tutte le regole registrate**, il loro **endpoint**, i **metodi HTTP ammessi** e l'**ordine esatto** in cui Flask le vede, la CLI di Flask mette a disposizione il comando `flask routes`:

```bash
# Mostra in una tabella ordinata tutte le regole di routing dell'applicazione
flask --app app routes
```

Output tipico di `flask --app app routes`:

```text
Endpoint        Methods    Rule
--------------  ---------  -----------------------
about           GET        /about
index           GET        /
static          GET        /static/<path:filename>
task            GET        /task/<int:id>
utente          GET        /utente/<nome>
```

> **Nota**: vedrai quasi sempre una riga `static -> /static/<path:filename>`. La crea Flask automaticamente per servire eventuali file CSS, JavaScript o immagini dalla cartella `static/` (la useremo nei capitoli su HTML e template).

### Domanda 5
Eseguendo `flask --app app routes`, noti che nella colonna `Methods` accanto a `index` compare `GET`, mentre nell'output di `print(app.url_map)` avevi visto `(GET, OPTIONS, HEAD)`. Perché `flask routes` non mostra `HEAD` e `OPTIONS`? *(Suggerimento: per leggibilità, quali metodi aggiunge Flask da solo?)*

[Vai alla risposta](risposte.md#risposta-5)

---

## Riepilogo

1. Il **routing** mappa ogni URL a una view function dentro **`app.url_map`**; se nessuna regola corrisponde, Flask risponde **`404 Not Found`**.
2. Lo **slash finale** conta: `/about/` reindirizza `/about` verso `/about/`; invece `/about` senza slash restituisce `404` se chiamato come `/about/`.
3. Le **variabili nell'URL** usano i **converter** (`string`/`str` di default, `int`, `float`, `path`, `uuid`) per validare e convertire il valore prima di passarlo come parametro nominale alla view (il nome del parametro deve coincidere con quello tra `<...>`).
4. Di default una route accetta solo **`GET`**; per accettare altri metodi si usa **`methods=['GET', 'POST']`**, altrimenti un metodo non permesso genera **`405 Method Not Allowed`**.
5. **`url_for('nome_funzione', ...)`** genera gli URL dinamicamente dall'endpoint, evitando URL scritti a mano (*hard-coded*).
6. **`redirect(url_for(...), code=302)`** invia una risposta `3xx` (`301` permanente, `302` temporaneo, `303` dopo `POST`) con header `Location` che fa eseguire al browser una seconda richiesta.
7. **`abort(404)`** / **`abort(403)`** interrompono subito una view per restituire errori HTTP controllati.
8. Con **`flask --app app routes`** ispezioni dal terminale tutte le regole, gli endpoint e i metodi attivi.

### Domanda 6
Stai costruendo la Todo List e hai bisogno di tre cose: 

1. una route `/task/<int:id>` che restituisca `404` se l'ID non è nel dizionario dei task; 
2. una vecchia route `/lista` che sposti permanentemente il browser su `/`; 
3. evitare di scrivere `"/"` a mano dentro `redirect(...)`. 

Quali funzioni di Flask importi e usi per ciascun punto?

[Vai alla risposta](risposte.md#risposta-6)

---

## Errori comuni

### 1. Scrivere gli URL a mano (*hard-coding*) invece di usare `url_for`
- **Sintomo**: cambiando un percorso in `@app.route(...)` (es. da `/about` a `/info`), tutti i link o i `redirect("/about")` dell'app iniziano a dare `404 Not Found`.
- **Causato da**: aver scritto stringhe URL fisse nei link HTML o dentro `redirect(...)` invece di generare l'indirizzo tramite l'endpoint della funzione.
- **Correzione**: importa `url_for` da `flask` e usa sempre `url_for("nome_funzione", ...)` per costruire gli URL.
- **Come riconoscerlo in futuro**: ogni volta che vedi una stringa che inizia con `'/'` dentro `href="..."` o `redirect("...")` nel tuo codice Python, sostituiscila con `url_for(...)`.

### 2. Usare `<id>` senza converter e confrontare stringhe con interi
- **Sintomo**: il percorso `/task/1` esiste nei tuoi dati (chiave intera `1` in un dizionario o lista), ma la pagina mostra sempre "task non trovato" oppure solleva `TypeError`.
- **Causato da**: aver scritto `@app.route("/task/<id>")` invece di `@app.route("/task/<int:id>")`. Senza converter, Flask usa `string` e passa `"1"` (`str`), che in Python è diverso da `1` (`int`): `"1" in {1: "..."}` vale `False`!
- **Correzione**: aggiungi sempre il converter corretto, cioè `@app.route("/task/<int:id>")`.
- **Come riconoscerlo in futuro**: quando un valore numerico estratto dall'URL non trova corrispondenza nei dati o causa errori in operazioni matematiche, controlla la presenza di `int:` nella route.

### 3. Dimenticare `methods` per le richieste `POST`
- **Sintomo**: inviando una richiesta `POST` a una route ottieni lo status **`405 Method Not Allowed`** nel terminale e nel browser.
- **Causato da**: `@app.route("/nuovo")` senza il parametro `methods` accetta di default solo `GET` (oltre a `HEAD` e `OPTIONS`).
- **Correzione**: aggiungi `methods=["GET", "POST"]` (o `methods=["POST"]`) al decoratore `@app.route(...)`.
- **Come riconoscerlo in futuro**: lo status code `405` nei log significa quasi sempre che l'URL esiste, ma manca il metodo richiesto nella lista `methods=[...]` della route.

---

## Per approfondire

- [Documentazione ufficiale di Flask — Quickstart: Routing, Variable Rules, Unique URLs, HTTP Methods, URL Building, Redirects and Errors](https://flask.palletsprojects.com/en/stable/quickstart/#routing)
- [Documentazione ufficiale di Flask — API: `Flask.route`, `url_for`, `redirect`, `abort`](https://flask.palletsprojects.com/en/stable/api/)
- [Documentazione ufficiale di Flask — CLI (`flask routes`)](https://flask.palletsprojects.com/en/stable/cli/)
- [Documentazione ufficiale di Werkzeug — URL Routing e Built-in Converters](https://werkzeug.palletsprojects.com/en/stable/routing/)

---

**Ponte verso il prossimo capitolo:** Sappiamo ora come scegliere la funzione giusta per ogni URL. Nel prossimo capitolo vedremo tutto ciò che sta *dentro* la richiesta HTTP (query string, header, cookie, dati) e come costruire risposte complete con l'oggetto `Response`.

## Cosa fare ora?  

- **Esercizi:** [Esercizi](esercizi.md) 
- **Capitolo successivo:** [Request e Response](../5_request_e_response/teoria.md)
