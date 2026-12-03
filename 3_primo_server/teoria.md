# La prima app

## Introduzione

Nel capitolo precedente abbiamo installato Flask nella cartella del progetto `todolist`. Finora però non abbiamo ancora eseguito una sola riga di codice Flask. In questo capitolo scriviamo la nostra **prima applicazione web funzionante** in sole cinque righe e la avviamo sul nostro computer. Soprattutto, apriamo il cofano per capire **cosa succede riga per riga**, dal momento in cui premi Invio nel browser fino a quando compare la pagina effettiva, imparando anche a leggere i log del terminale e i messaggi di errore quando qualcosa va storto.

---

## Richiamo dai capitoli precedenti

- **Capitolo 1**: il web funziona tramite richieste e risposte **HTTP** tra un **client** (browser o `curl`) e un **server** in ascolto su una porta. Ogni risposta ha uno **status code** (es. `200 OK`, `404 Not Found`), degli **header** (es. `Content-Type`) e un **body**.
- **Capitolo 2**: un **framework** applica l'*Inversione del Controllo* (è lui a chiamare le nostre funzioni). Abbiamo creato la cartella `todolist` e installato Flask con `pip install flask` (che include **Werkzeug**, il motore WSGI e server di sviluppo).

---

## 1. `app.py` minimo: import, `Flask(__name__)` e significato di `__name__`

Per creare un server web con Flask ci basta un file Python dentro la cartella `todolist`. Per convenzione, questo file si chiama `app.py` (ricordando dal Capitolo 2 di **non** chiamarlo mai `flask.py`).

Ecco le prime tre righe fondamentali:

```python
# Importa la classe Flask dal pacchetto flask
from flask import Flask

# Crea l'istanza dell'applicazione Flask passando il nome del modulo corrente
app = Flask(__name__)
```

Analizziamo cosa succede in queste due istruzioni:

1. **`from flask import Flask`**: importiamo la classe principale del framework (nota la `F` maiuscola: `flask` è il pacchetto, `Flask` è la classe).
2. **`app = Flask(__name__)`**: creiamo un oggetto (istanza) della classe `Flask`. Questo oggetto `app` è il **cuore** della nostra applicazione web: raccoglierà gli URL, riceverà le richieste e coordinerà le risposte.

### Cosa significa `__name__`?
In Python, `__name__` è una variabile speciale predefinita che contiene il **nome del modulo corrente**:
- Se il file `app.py` viene importato da un altro modulo (o caricato dal comando `flask run`), `__name__` vale `"app"`.
- Se invece esegui direttamente `python app.py`, `__name__` vale `"__main__"`.

**Perché Flask vuole `__name__`?**
Flask usa questo valore per capire **dove si trova il tuo codice sul disco**. In questo modo saprà automaticamente in quale cartella cercare file collegati al progetto, come i template HTML (cartella `templates/`) e i fogli di stile CSS o immagini (cartella `static/`), che useremo nei prossimi capitoli.

| Elemento | Tipo | Scopo | Documentazione |
|---|---|---|---|
| `Flask(import_name)` | Classe | Crea l'applicazione WSGI centrale | [Flask API — Flask](https://flask.palletsprojects.com/en/stable/api/#flask.Flask) |
| `__name__` | `str` | Indica a Flask il modulo/percorso base da cui caricare risorse | [Flask Quickstart](https://flask.palletsprojects.com/en/stable/quickstart/) |

---

## 2. Una *view function* che restituisce `'<h1>Funziona tutto</h1>'`

Una **view function** (o semplicemente **view**, "funzione vista") è una normale funzione Python che Flask esegue quando arriva una richiesta per un certo URL, e il cui valore di ritorno diventa la risposta inviata al client.

Aggiungiamo la nostra prima view function al file `app.py`:

```python
# Importa la classe Flask dal pacchetto flask
from flask import Flask

# Crea l'istanza dell'applicazione
app = Flask(__name__)

# Associa l'URL principale "/" alla funzione definita subito sotto
@app.route("/")
def home():
    # Restituisce una stringa HTML che sarà il body della risposta HTTP
    return "<h1>Funziona tutto</h1>"
```

Osserva quanto è diverso rispetto al server scritto a mano nel Capitolo 1 con `http.server`:
- Non apriamo nessun socket manualmente.
- Non chiamiamo `send_response(200)` né `send_header(...)`.
- Non convertiamo la stringa in byte con `.encode("utf-8")`.

La funzione `home()` restituisce semplicemente una stringa Python contenente HTML: `'<h1>Funziona tutto</h1>'`.

---

## 3. Il decoratore `@app.route('/')`: cosa registra

Senza la riga `@app.route("/")`, la funzione `home()` sarebbe solo una funzione Python isolata: Flask non saprebbe mai quando chiamarla.

Ricordiamo dai prerequisiti di Python cos'è un **decoratore**: una sintassi compatta (`@decoratore` sopra una `def`) che prende la funzione definita sotto e la passa a un'altra funzione per "arricchirla" o registrarla.

In questo caso, `@app.route("/")`:
1. **Registra** una regola interna nell'oggetto `app` (precisamente in `app.url_map`).
2. Dice a Flask: *"Quando arriva una richiesta HTTP per il percorso `'/'` (la pagina principale del sito), esegui la funzione `home()`"*.
3. Restituisce la funzione `home` invariata, pronta per essere chiamata da Flask al momento giusto.

> **Nota**: il concetto completo di **routing** (più URL, parametri dinamici, metodi HTTP) sarà il tema del **Capitolo 4**. Qui ci basta capire che `@app.route("/")` collega un percorso URL a una funzione Python.

### Cosa succede quando scrivi `@app.route("/")`

**Fase 1: all'avvio dell'app (la registrazione)**

1. Python legge il file dall'alto e arriva alla riga `@app.route("/")`
2. Chiama `app.route("/")`, che restituisce il vero decoratore
3. Il decoratore riceve la funzione `home` e la registra in due posti:
   - `app.url_map`: la regola "il percorso `/` corrisponde all'endpoint `home`"
   - `app.view_functions`: l'elenco "endpoint `home` → funzione `home`"
4. Restituisce `home` invariata: non cambia la funzione, la registra soltanto

**Fase 2: a ogni richiesta (l'uso)**

5. Arriva una richiesta per `/`
6. Flask cerca il percorso in `app.url_map` e trova l'endpoint `home`
7. Da `app.view_functions` recupera la funzione `home`
8. *Flask* chiama `home()` e usa il valore restituito per costruire la risposta

| Quando | Cosa succede | Chi lo fa |
|---|---|---|
| Avvio dell'app | La funzione viene registrata nella mappa | Il decoratore |
| Richiesta | Si cerca l'URL nella mappa e si chiama la funzione | Flask |

```python
from flask import Flask

app = Flask(__name__)

# La registrazione avviene qui, appena Python esegue questa riga
@app.route("/")
def home():
    return "<h1>Funziona tutto</h1>"

# Guardiamo cosa ha registrato il decoratore
print("url_map >>> ", app.url_map)         # la mappa degli URL
print("\nview_functions >>> ", app.view_functions)  # endpoint -> funzione
```

```bash
url_map >>>  Map([<Rule '/static/<filename>' (OPTIONS, GET, HEAD) -> static>,
 <Rule '/' (OPTIONS, GET, HEAD) -> home>])

view_functions >>>  {'static': <function Flask.__init__.<locals>.<lambda> at 0x000001A7CA0575E0>, 'home': <function home at 0x000001A7CD488A90>}
```

![route into function](./assets/route_into_function.png)

### Domanda 1
Se in `app.py` scrivessimo `def home(): return "<h1>Funziona tutto</h1>"` **senza** il decoratore `@app.route("/")` sopra, cosa comparirebbe dentro `app.url_map`? E cosa succederebbe visitando `http://127.0.0.1:5000/`?

[Vai alla risposta](risposte.md#risposta-1)

---

## 4. Avvio: `flask --app app run`, host e porta di default

Con il file `app.py` salvato nella cartella `todolist` (e l'ambiente virtuale `venv` attivo), avviamo il server dal terminale con il comando ufficiale della CLI di Flask:

```bash
# Avvia il server di sviluppo cercando l'oggetto Flask nel file app.py
flask --app app run
```

Vedrai un output molto simile a questo:

```text
 * Serving Flask app 'app'
 * Debug mode: off
WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
```

### Cosa significano i parametri di avvio?
- **`--app app`**: dice a Flask il nome del modulo Python (senza `.py`) in cui cercare l'istanza `Flask`. *Nota dalla documentazione ufficiale*: se il file si chiama esattamente `app.py` o `wsgi.py`, Flask lo rileva in automatico e si può scrivere solo `flask run`. Tuttavia, usare sempre `--app <nome_file>` è una buona abitudine esplicita (utile appena avrai file con nomi diversi).
- **Host di default `127.0.0.1`**: è l'indirizzo di *loopback* (`localhost`), cioè **solo il tuo computer** può contattare il server. Gli altri dispositivi sulla stessa rete Wi-Fi non possono raggiungerlo (scelta di sicurezza predefinita).
- **Porta di default `5000`**: è la porta su cui Flask rimane in ascolto. L'indirizzo completo da aprire nel browser è quindi `http://127.0.0.1:5000`.
- **`Press CTRL+C to quit`**: il server resta in esecuzione continua finché non lo fermi premendo `Ctrl + C` nel terminale.

### Come cambiare porta e host
Se la porta `5000` è già occupata oppure vuoi esporre l'app sulla rete locale, puoi usare le opzioni da riga di comando:

| Opzione CLI | Abbreviazione | Valore default | Effetto | Documentazione |
|---|---|---|---|---|
| `--app NOME` | `-A` | Auto (`app.py` / `wsgi.py`) | Indica il modulo o factory da caricare | [Flask CLI](https://flask.palletsprojects.com/en/stable/cli/) |
| `--port NUMERO` | `-p` | `5000` | Cambia la porta di ascolto | [Flask CLI](https://flask.palletsprojects.com/en/stable/cli/) |
| `--host INDIRIZZO` | `-h` | `127.0.0.1` | Cambia l'interfaccia di rete (es. `0.0.0.0` per tutte) | [Flask CLI](https://flask.palletsprojects.com/en/stable/cli/) |
| `--debug` | — | Disattivo (`off`) | Attiva debug mode e reloader automatico | [Flask Debugging](https://flask.palletsprojects.com/en/stable/debugging/) |

```bash
# Avvia la stessa app sulla porta 5001 invece della 5000 di default
flask --app app run --port 5001
```

Per rendere visibile l'app anche ad altri dispositivi nella stessa rete locale (ad esempio uno smartphone per testarla):

```bash
# Ascolta su tutte le interfacce di rete disponibili sulla porta 5001
flask --app app run --host 0.0.0.0 --port 5001
```

### Domanda 2
Avviando il server con `flask --app app run` senza altre opzioni, un tuo collega seduto accanto a te sulla stessa rete Wi-Fi può aprire la pagina usando il tuo indirizzo IP? Perché?

[Vai alla risposta](risposte.md#risposta-2)

---

## 5. Cosa vuol dire "development server" e perché non è per produzione

Quando avvii Flask con `flask run`, compare subito un messaggio giallo/rosso in maiuscolo:

```text
WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
```

```bash
# Eseguendo flask run compare sempre l'avviso sul server di sviluppo
flask --app app run
```

Perché Werkzeug/Flask ci avvisa così chiaramente? Un **development server** (server di sviluppo) è progettato per **comodità di chi programma**, non per **sicurezza, velocità e traffico reale**:

1. **Concorrenza limitata**: è pensato per gestire un solo sviluppatore (o pochi test locali) alla volta, non centinaia di utenti simultanei.
2. **Nessuna robustezza contro attacchi reali**: non gestisce protezioni avanzate contro connessioni lente, richieste malformate su larga scala o crash di processo.
3. **Priorità al feedback rapido**: include strumenti comodi come il reloader e il debugger che in produzione sarebbero un rischio o un rallentamento.

In **produzione**, Flask non si avvia con `flask run`, ma viene affidato a un **server WSGI di produzione** come **Gunicorn** o **Waitress**, progettato per gestire molte richieste in parallelo in modo sicuro e stabile.

---

## 6. WSGI: cos'è e perché esiste

Nel punto precedente l'avviso di Flask diceva: *"Use a production WSGI server instead"*. Che cos'è esattamente **WSGI**?

Prima di WSGI, ogni framework web Python parlava in un modo diverso con i server web (Apache, Nginx, ecc.). Se sceglievi un framework, eri quasi bloccato su un solo server.

**WSGI** (*Web Server Gateway Interface*) risolve il problema definendo **un contratto standard** (una semplice interfaccia a chiamata di funzione) tra due mondi:

- **Il Server WSGI** (es. il server di sviluppo di Werkzeug oggi, oppure Gunicorn in produzione): si occupa di rete, socket TCP, lettura dei byte HTTP e scrittura delle risposte sulla rete.
- **L'Applicazione WSGI** (es. la tua app `Flask`): riceve la richiesta già tradotta in un dizionario Python (`environ`), esegue la logica dell'app e restituisce la risposta al server.

Grazie a WSGI, puoi sviluppare la tua app Flask sul server di sviluppo di Werkzeug e poi portarla su Gunicorn o Waitress **senza cambiare una sola riga del codice della tua app**.

### Com'è fatta un'applicazione WSGI sotto il cofano?
Qualsiasi applicazione WSGI è semplicemente un oggetto chiamabile (una funzione o un'istanza con `__call__`, proprio come `app = Flask(__name__)`) che accetta due argomenti:
1. **`environ`**: un dizionario Python con tutti i dati della richiesta HTTP (metodo `REQUEST_METHOD`, percorso `PATH_INFO`, header, ecc.).
2. **`start_response`**: una funzione fornita dal server che l'app chiama per comunicare lo status code e gli header della risposta.

L'applicazione restituisce poi un iterabile di byte (il body della risposta).

### Il contratto WSGI: chi chiama chi, passo per passo

1. Il **server WSGI** riceve i byte della richiesta dalla rete e li legge (socket, parsing HTTP: il lavoro del capitolo 1)
2. Costruisce un dizionario Python con i dati della richiesta: `environ`
3. **Chiama l'applicazione**: `app(environ, start_response)`
4. L'applicazione legge `environ` ed esegue la sua logica
5. Chiama `start_response(status, headers)` per comunicare status code e header
6. **Restituisce il body** come lista di byte
7. Il server scrive sulla rete status, header e body, e la richiesta è conclusa

| Chi | Cosa fa |
|---|---|
| Server WSGI | Rete, lettura della richiesta, creazione di `environ`, invio della risposta |
| Applicazione WSGI | Logica, `start_response`, restituzione del body |
| Il contratto | `app(environ, start_response)` → iterabile di byte |

**E con Flask?** Il passo 3 non cambia: il server chiama sempre `app(environ, start_response)`. Dentro, Flask fa il lavoro dei passi 4-6 al posto nostro: legge `environ`, cerca l'URL in `url_map`, chiama la nostra funzione e trasforma la stringa restituita in status, header e body.

```python
# Prova rapida: l'oggetto Flask è un'applicazione WSGI, cioè un "chiamabile"
from flask import Flask

app = Flask(__name__)
print(callable(app))  # True: il server può chiamarlo con (environ, start_response)
```

```python
# Esempio dimostrativo (senza Flask): un'applicazione WSGI pura secondo PEP 3333
# Usa solo la libreria standard di Python (wsgiref)
from wsgiref.simple_server import make_server


# Il server WSGI chiamerà questa funzione a ogni richiesta HTTP
def app_wsgi_minima(environ, start_response):
    # 1. Comunichiamo al server lo status code e gli header della risposta
    status = "200 OK"
    headers = [("Content-Type", "text/html; charset=utf-8")]
    start_response(status, headers)

    # 2. Restituiamo il body come lista di byte (codificati in UTF-8)
    body = "<h1>Funziona tutto via WSGI puro!</h1>".encode("utf-8")
    return [body]


if __name__ == "__main__":
    # Avviamo un server WSGI minimale sulla porta 8000
    server = make_server("127.0.0.1", 8000, app_wsgi_minima)
    print("Server WSGI puro attivo su http://127.0.0.1:8000")
    server.serve_forever()
```

Confrontando questo esempio con `app.py`, capisci subito cosa fa Flask per te: Flask **è** una funzione/oggetto WSGI (`app`) che nasconde `environ`, `start_response` e la codifica manuale in byte, lasciandoti scrivere solo `@app.route("/")` e `return "<h1>Funziona tutto</h1>"`.

### Domanda 3
Perché esiste lo standard WSGI e qual è il vantaggio pratico per chi scrive un'applicazione con Flask?

[Vai alla risposta](risposte.md#risposta-3)

---

## 7. Il ciclo completo: dal browser alla risposta

Mettiamo ora insieme ciò che abbiamo visto nel Capitolo 1 (protocollo HTTP) con i nuovi componenti di Flask appena scoperti. Quando digiti `http://127.0.0.1:5000/` nel browser e premi Invio, accadono **sei passaggi precisi**:

1. **Browser (Client)**: apre una connessione verso `127.0.0.1:5000` e invia una richiesta HTTP grezza (`GET / HTTP/1.1` + header).
2. **Server di sviluppo (Werkzeug)**: è in ascolto sulla porta `5000`, riceve i byte della richiesta HTTP e li traduce nei dati standard previsti da WSGI (`environ`).
3. **Interfaccia WSGI**: il server invoca l'oggetto `app` di Flask passandogli la richiesta (`environ`) e il canale per rispondere (`start_response`).
4. **Flask (Routing)**: Flask legge il path richiesto (`"/"`), consulta `app.url_map` e scopre che corrisponde alla funzione `home()`.
5. **View function (`home`)**: Flask esegue `home()`, che restituisce la stringa `"<h1>Funziona tutto</h1>"`.
6. **Risposta (Response → Server → Browser)**: Flask impacchetta quella stringa in una risposta HTTP completa (`200 OK`, header `Content-Type: text/html; charset=utf-8`, body), la restituisce tramite WSGI al server di sviluppo, che la spedisce al browser; il browser interpreta l'HTML e disegna il titolo sullo schermo.

![flusso completo dal browser alla risposta](./assets/flusso_browser_risposta.png)

---

## 8. Cosa restituisce davvero una *view*: da stringa a `Response`

Quando scrivi `return "<h1>Funziona tutto</h1>"`, potresti pensare che sulla rete viaggi semplicemente quella stringa Python. In realtà il protocollo HTTP richiede **status code**, **header** e **body in byte**.

Flask si occupa automaticamente della conversione tramite il metodo interno `make_response()`:

- **Valore restituito da `home()`**: una stringa `"<h1>Funziona tutto</h1>"`.
- **Oggetto `Response` costruito da Flask**:
  - **Status code di default**: `200 OK`
  - **Header `Content-Type` di default**: `text/html; charset=utf-8` (ecco perché il browser la renderizza come HTML e non come testo grezzo!)
  - **Header `Content-Length`**: calcolato automaticamente in byte (`27` nel caso di `<h1>Funziona tutto</h1>`).
  - **Body**: la stringa codificata in byte UTF-8.

Possiamo verificare dal terminale gli header esatti generati da Flask usando `curl -i` (il flag `-i` include gli header nella stampa), oppure aprendo la scheda **Network** dei **DevTools** del browser (`F12`).

```bash
# Invia una richiesta GET a Flask mostrando sia gli header di risposta sia il body
curl -i http://127.0.0.1:5000/
```

L'output di `curl -i` sarà simile a questo:

```http
HTTP/1.1 200 OK
Server: Werkzeug/3.x.x Python/3.x.x
Date: ...
Content-Type: text/html; charset=utf-8
Content-Length: 27
Connection: close

<h1>Funziona tutto</h1>
```

> **Nota**: se in un caso particolare volessi restituire testo semplice invece di HTML (o cambiare status code senza aspettare il Capitolo 5), Flask accetta anche una tupla `(body, status, headers)` oppure un oggetto `Response` creato esplicitamente: ad esempio `return "Solo testo", 200, {"Content-Type": "text/plain; charset=utf-8"}`. Nel **Capitolo 5** vedremo l'oggetto `Response` in dettaglio.

### Domanda 4
Se nella view `home()` restituisci la stringa `"Ciao"` senza specificare nulla altro, quale status code e quale `Content-Type` invierà Flask al browser?

[Vai alla risposta](risposte.md#risposta-4)

---

## 9. Leggere i log del terminale: righe di accesso e status code

Mentre il server è in esecuzione, ogni richiesta ricevuta viene stampata nel terminale sotto forma di **riga di log** (log degli accessi). Saper leggere queste righe ti fa capire subito cosa sta chiedendo il client e come ha risposto il server.

Immagina di eseguire due richieste consecutive, una verso `/` (che esiste) e una verso `/inesistente` (che non è registrata in `app.url_map`):

```bash
# Prima richiesta: route esistente (restituirà 200)
curl -i http://127.0.0.1:5000/

# Seconda richiesta: route non esistente (restituirà 404)
curl -i http://127.0.0.1:5000/inesistente
```

Nel terminale dove gira `flask --app app run` appariranno due righe come queste:

```text
127.0.0.1 - - [01/Dec/2026 20:40:00] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [01/Dec/2026 20:40:05] "GET /inesistente HTTP/1.1" 404 -
```

Scomponiamo ogni singolo pezzo della riga di log:

| Parte del log | Esempio | Significato |
|---|---|---|
| Indirizzo IP del client | `127.0.0.1` | Chi ha fatto la richiesta (qui il nostro stesso PC) |
| Trattini `- -` | `- -` | Campi storici del formato *Common Log* (identità/utente HTTP, quasi sempre `-`) |
| Data e ora | `[01/Dec/2026 20:40:00]` | Quando il server ha gestito la richiesta |
| Riga di richiesta HTTP | `"GET / HTTP/1.1"` | **Metodo** (`GET`), **path** (`/` o `/inesistente`) e versione HTTP (`HTTP/1.1`) |
| Status code | `200` o `404` | Esito della risposta (`200` = trovata e inviata; `404` = nessuna route corrisponde) |
| Dimensione / extra | `-` | Dimensione in byte (nel server di sviluppo di Werkzeug spesso è `-`) |

> **Consiglio pratico**: aprendo `http://127.0.0.1:5000/` da un browser (Chrome, Firefox, Edge), nei log potresti vedere **una seconda riga** con `"GET /favicon.ico HTTP/1.1" 404 -`. È normale. Il browser chiede automaticamente l'icona della scheda (`favicon.ico`); siccome non l'abbiamo ancora creata, Flask risponde correttamente `404`.

---

## 10. Modalità debug (`--debug`) e *reloader*

Prova ora a modificare il testo in `app.py` mentre `flask --app app run` è avviato, salvando il file e ricaricando la pagina nel browser. Cosa succede? **Niente**: il browser mostra ancora il vecchio testo!

Perché? Perché all'avvio Python ha caricato `app.py` in memoria una volta sola. Senza la modalità debug, per vedere ogni modifica dovresti fermare il server (`Ctrl + C`) e riavviarlo a mano ogni volta.

Per lavorare comodamente in sviluppo esiste il flag `--debug`:

```bash
# Avvia Flask attivando sia il reloader automatico sia il debugger interattivo
flask --app app run --debug
```

Nel terminale l'output cambia così:

```text
 * Serving Flask app 'app'
 * Debug mode: on
WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
 * Restarting with stat
 * Debugger is active!
 * Debugger PIN: 123-456-789
```

La modalità `--debug` attiva due strumenti fondamentali:
1. **Reloader (`* Restarting with stat`)**: osserva i file Python del progetto. Appena salvi una modifica su `app.py`, il server si **riavvia automaticamente** in meno di un secondo. Devi solo ricaricare la pagina nel browser.
2. **Debugger**: mostra errori dettagliati (traceback) direttamente nel browser quando una view fallisce.

```bash
# Avvio in modalità debug: dopo l'avvio, modifica il testo in app.py, salva il file
# e osserva nel terminale la riga "* Detected change in '...app.py', reloading"
flask --app app run --debug
```

### Domanda 5
Stai usando `flask --app app run` (senza `--debug`). Modifichi `return "<h1>Funziona tutto</h1>"` in `return "<h1>Todo List</h1>"`, salvi `app.py` e ricarichi il browser, ma vedi ancora `Funziona tutto`. Perché succede e quali sono i due modi per risolvere?

[Vai alla risposta](risposte.md#risposta-5)

---

## 11. Leggere un traceback di errore (base)

Capiterà di scrivere codice che lancia un'eccezione Python mentre Flask gestisce una richiesta. Saper leggere un **traceback** senza farsi prendere dal panico è una delle abilità più utili di tutto il corso.

Proviamo a provocare volutamente un errore nel nostro esempio guida `app.py`: una divisione per zero (`1 / 0`).

```python
# Esempio con errore matematico intenzionale (ZeroDivisionError) per leggere il traceback
from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    # Errore intenzionale: divisione per zero -> solleva ZeroDivisionError
    risultato = 1 / 0
    return f"<h1>Risultato: {risultato}</h1>"
```

Quando visiti `http://127.0.0.1:5000/` (anche senza `--debug`), nel terminale comparirà un blocco lungo come questo, e il server risponderà al client con status **`500 Internal Server Error`**:

```text
[2026-12-01 20:42:10,123] ERROR in app: Exception on / [GET]
Traceback (most recent call last):
  File ".../site-packages/flask/app.py", line 1511, in wsgi_app
    response = self.full_dispatch_request()
  ... (altre chiamate interne di Flask) ...
  File ".../todolist/app.py", line 10, in home
    risultato = 1 / 0
                ~~^~~
ZeroDivisionError: division by zero
127.0.0.1 - - [01/Dec/2026 20:42:10] "GET / HTTP/1.1" 500 -
```

### Regola d'oro: il traceback si legge **dal basso verso l'alto**!
1. **Ultima riga (il tipo e il messaggio dell'errore)**: `ZeroDivisionError: division by zero` (oppure `NameError: name 'titolo_non_definito' is not defined`). Ti dice *cosa* si è rotto.
2. **Penultimo blocco (il primo file *tuo* partendo dal basso)**: cerca il percorso del tuo progetto (`todolist/app.py`), il numero di riga (`line 10`), la funzione (`in home`) e la riga di codice esatta (`risultato = 1 / 0`). Ti dice *dove* nel tuo codice è successo.
3. **Righe più in alto (`site-packages/flask/...`)**: sono i passaggi interni con cui Flask aveva chiamato la tua funzione. Quasi mai l'errore è dentro Flask: guarda prima i **tuoi** file vicino al fondo del traceback!
4. **Riga di log finale**: `"GET / HTTP/1.1" 500 -`. Lo status `500` conferma che il server ha avuto un errore interno non gestito.

---

## 12. Debugger interattivo e sicurezza

Se esegui l'esempio con `return 1 / 0` avendo avviato il server con `--debug`, invece di una generica pagina bianca `"Internal Server Error"`, Flask/Werkzeug mostra nel browser un **debugger interattivo** colorato con l'intero traceback.

```python
# Esegui questo file con: flask --app app run --debug
# e visita http://127.0.0.1:5000/ per vedere il debugger interattivo nel browser
from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    # Provoca ZeroDivisionError per attivare la pagina del debugger di Werkzeug
    return str(1 / 0)
```

Cliccando sull'icona del terminale accanto a una riga del traceback (dopo aver inserito il **Debugger PIN** stampato sul tuo terminale), puoi aprire una **console Python interattiva direttamente nel browser** per ispezionare il valore delle variabili nel momento esatto del crash.

**Pericolo**: il debugger interattivo di Werkzeug permette di **eseguire codice Python arbitrario dal browser**. Per questo motivo, secondo la documentazione ufficiale di Flask ([Debugging Application Errors](https://flask.palletsprojects.com/en/stable/debugging/)), **non devi MAI attivare `--debug` o `debug=True` in produzione** o su un server accessibile pubblicamente: chiunque provocasse un errore potrebbe tentare di accedere al server o ai dati dell'applicazione.

---

## Riepilogo

1. Un'app Flask minima si crea importando `Flask`, istanziando `app = Flask(__name__)` e decorando una *view function* con `@app.route("/")`.
2. `__name__` comunica a Flask il nome del modulo corrente per localizzare file futuri (come template e file statici).
3. `@app.route("/")` registra una regola in `app.url_map` associando un URL alla funzione Python.
4. Il comando `flask --app app run` avvia il **development server** di Werkzeug su `http://127.0.0.1:5000` (solo locale), adatto allo sviluppo ma **mai** alla produzione.
5. **WSGI** (PEP 3333) è lo standard Python che separa il server web dall'applicazione Flask tramite l'interfaccia `(environ, start_response)`.
6. Una view che restituisce una stringa HTML viene convertita da Flask in una `Response` HTTP con status `200 OK` e `Content-Type: text/html; charset=utf-8`.
7. I log nel terminale mostrano IP, data, metodo + path + versione HTTP e status code (`200`, `404`, `500`); `--debug` aggiunge il **reloader** automatico e il debugger interattivo.
8. Un **traceback** si legge dal basso verso l'alto: prima il tipo di errore, poi la riga del tuo file.

### Domanda 6
Qual è il percorso completo di una richiesta HTTP dal momento in cui l'utente visita `http://127.0.0.1:5000/` fino alla comparsa di `<h1>Funziona tutto</h1>` sullo schermo?

[Vai alla risposta](risposte.md#risposta-6)

---

## Errori comuni

### 1. Dimenticare `--app` o avviare dal percorso sbagliato
- **Sintomo**: eseguendo `flask run` compare `Error: Could not locate a Flask application. Use the 'flask --app' option...` oppure `NoAppException`.
- **Causato da**: sei in una cartella diversa da `todolist` (dove non c'è `app.py`), oppure il tuo file si chiama in un altro modo (es. `server.py`) e non hai specificato `--app server`.
- **Correzione**: controlla la cartella corrente con `pwd` (o `cd`), assicurati di essere dentro `todolist` e avvia con `flask --app nome_file run`.
- **Come riconoscerlo in futuro**: ogni volta che vedi `Could not locate a Flask application`, verifica subito in quale cartella ti trovi e il nome esatto del file `.py`.

### 2. Modificare il codice senza riavviare (senza `--debug`)
- **Sintomo**: salvi una modifica in `app.py`, ricarichi la pagina nel browser, ma vedi sempre l'output precedente (o un vecchio errore).
- **Causato da**: il server è stato avviato senza `--debug`, quindi non ha attivo il *reloader* automatico e sta eseguendo la versione vecchia rimasta in memoria.
- **Correzione**: ferma il server con `Ctrl + C` e riavvialo con `flask --app app run --debug`.
- **Come riconoscerlo in futuro**: se le tue modifiche sembrano "ignorate" da Flask, guarda il terminale: se manca la riga `* Restarting with stat`, non sei in debug mode.

### 3. Lasciare il debugger attivo in produzione
- **Sintomo**: l'app pubblicata online mostra la schermata interattiva di Werkzeug su un errore `500` o viene avviata con `--debug` su un server pubblico (`--host 0.0.0.0`).
- **Causato da**: copia del comando di sviluppo locale in un ambiente accessibile ad altri utenti o a Internet.
- **Correzione**: **Pericolo** — disattiva sempre `--debug` (e `debug=True`) fuori dal tuo PC locale e usa un server WSGI di produzione come spiegato nella documentazione ufficiale.
- **Come riconoscerlo in futuro**: controlla sempre che nei comandi di deploy non compaia mai `--debug`, `FLASK_DEBUG=1` o `app.run(debug=True)`.

---

## Per approfondire

- [Documentazione ufficiale di Flask — Quickstart (A Minimal Application & Debug Mode)](https://flask.palletsprojects.com/en/stable/quickstart/)
- [Documentazione ufficiale di Flask — Command Line Interface (`flask run`)](https://flask.palletsprojects.com/en/stable/cli/)
- [Documentazione ufficiale di Flask — Development Server](https://flask.palletsprojects.com/en/stable/server/)
- [Documentazione ufficiale di Flask — Debugging Application Errors](https://flask.palletsprojects.com/en/stable/debugging/)
- [Documentazione ufficiale di Flask — API (`Flask` class)](https://flask.palletsprojects.com/en/stable/api/#flask.Flask)
- [Documentazione ufficiale di Werkzeug — Serving & Debugger](https://werkzeug.palletsprojects.com/en/stable/serving/)
- [Python PEP 3333 — Python Web Server Gateway Interface (WSGI)](https://peps.python.org/pep-3333/)
- [Libreria standard Python — `wsgiref.simple_server`](https://docs.python.org/3/library/wsgiref.html#module-wsgiref.simple_server)

---

## Cosa fare ora? 

- **Esercizi:** [Esercizi](esercizi.md)
- **Capitolo successivo:** [Routing](../4_routing/teoria.md)
