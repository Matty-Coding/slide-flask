# Cos'è Flask: framework, alternative e installazione

## Introduzione

Nel capitolo precedente abbiamo visto come funziona HTTP e come scrivere un piccolo server a mano con `http.server`. Scrivere ogni dettaglio a mano, però, diventa presto ripetitivo e soggetto ad errori. In questo capitolo capiamo cos'è un **framework** web, perché scegliamo **Flask** rispetto ad alternative come Django o FastAPI, come installarlo nella cartella del nostro progetto `todolist` e cosa viene installato insieme a lui.

---

## Richiamo dal capitolo precedente

Nel Capitolo 1 abbiamo visto che il web si basa sul modello **client-server** e sul protocollo **HTTP**: il client invia una richiesta (metodo, URL, header, eventuale body) e il server risponde (status code, header, body). Per farlo funzionare in Python abbiamo usato `http.server` della libreria standard.

---

## Cosa abbiamo fatto "a mano" e cosa vogliamo delegare

Nel mini server del capitolo precedente, ogni volta che arrivava una richiesta dovevamo gestire manualmente diversi passaggi:

1. **Ascolto sulla porta**: tenere aperto il socket e attendere connessioni in ingresso.
2. **Lettura e parsing della richiesta**: leggere il metodo (`GET`, `POST`), estrarre il path (`/task/3`), separare la query string.
3. **Composizione della risposta**: impostare lo status code (`send_response(200)`), scrivere gli header (`send_header(...)`), chiudere gli header (`end_headers()`) e codificare il body in byte (`encode("utf-8")`).

Quando l'app cresce (decine di URL diversi, form, errori, pagine HTML dinamiche), ripetere questo lavoro a mano per ogni pagina è scomodo e fragile. Vorremmo delegare tutta la parte ripetitiva del protocollo HTTP a uno strumento già pronto, concentrandoci solo sulla logica della nostra applicazione (ad esempio, gestire i task della **Todo List**).

### Chi fa cosa: capitolo 1 e Flask a confronto

| Passaggio | Capitolo 1 (`http.server`) | Con Flask |
|---|---|---|
| 1. Restare in ascolto sulla porta | `HTTPServer(...)` e `serve_forever()` | Il suo server di sviluppo, avviato con `flask --app app run` |
| 2. Leggere metodo e path | `do_GET`, `self.path` | Flask legge la richiesta e la mette a disposizione (oggetto `request`) |
| 3. Scegliere cosa eseguire per quell'URL | `if self.path == ...` scritto a mano per ogni pagina | `@app.route("/")` associa l'URL a una funzione |
| 4. Status code e header | `send_response(200)`, `send_header(...)`, `end_headers()` | Li aggiunge Flask (200 e `text/html`) |
| 5. Body in byte | `.encode("utf-8")` e `wfile.write(...)` | Flask converte la stringa che restituiamo |
| 6. Contenuto della pagina | Il nostro codice | Il nostro codice: `return "<h1>Ciao</h1>"` |

**Flusso in una riga:** browser → server di sviluppo → Flask sceglie la funzione dall'URL → la nostra funzione restituisce una stringa → Flask la trasforma in risposta HTTP → server → browser.

![server a mano vs flask](./assets/server_a_mano_vs_flask.png)

```python
# --- APPROCCIO CAPITOLO 1 (http.server) ---
# Dobbiamo gestire manualmente status code, header e codifica in byte
from http.server import BaseHTTPRequestHandler, HTTPServer

class MioHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Impostiamo a mano lo status code 200
        self.send_response(200)
        # Impostiamo a mano l'header Content-Type
        self.send_header("Content-Type", "text/html; charset=utf-8")
        # Chiudiamo la sezione header
        self.end_headers()
        # Scriviamo il body convertendolo in byte
        self.wfile.write("<h1>Ciao</h1>".encode("utf-8"))

# --- APPROCCIO FLASK (anticipazione, lo vedremo nel Cap. 3) ---
# Flask si occupa di ascolto, parsing, header e codifica al posto nostro
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    # Restituiamo solo una stringa: Flask costruisce la risposta HTTP completa
    return "<h1>Ciao</h1>"
```

### Domanda 1
Osservando i due snippet qui sopra, quali operazioni presenti in `BaseHTTPRequestHandler` spariscono completamente nella versione con Flask?

[Vai alla risposta](risposte.md#risposta-1)

---

## 2. Libreria vs framework: chi chiama chi

Spesso si confondono i termini **libreria** e **framework**. La differenza fondamentale sta in **chi ha il controllo del flusso** del programma (principio noto come **Inversione del Controllo**, *Inversion of Control*):

- **Libreria**: è un insieme di funzioni o classi che **il tuo codice chiama** quando ne ha bisogno. Tu decidi l'ordine delle operazioni. Esempio: `json.dumps(dati)` o `math.sqrt(16)`.
- **Framework**: è una struttura portante che **chiama il tuo codice** al momento giusto. Tu scrivi delle funzioni e le registri nel framework; quando arriva una richiesta HTTP, è il framework a decidere quale tua funzione eseguire.

### Chi chiama chi: i due flussi a confronto

**Libreria: il flusso lo guidi tu**

1. Il tuo programma parte dalla prima riga
2. A un certo punto *tu* chiami `json.dumps(dati)`
3. La funzione fa il suo lavoro e restituisce il risultato **a te**
4. Il tuo programma continua dalla riga successiva

**Framework: il flusso lo guida il framework**

1. Il tuo programma registra le funzioni (`@app.route("/")`) e poi cede il controllo a Flask
2. Flask resta in attesa di richieste
3. Arriva una richiesta per `/`
4. *Flask* decide che serve `home()` e la chiama
5. `home()` restituisce una stringa **a Flask**
6. Flask la trasforma in risposta HTTP e la invia al client

| | Libreria | Framework |
|---|---|---|
| Chi chiama chi | Il tuo codice chiama la libreria | Il framework chiama il tuo codice |
| Chi decide l'ordine | Tu | Il framework |
| A chi torna il risultato | A te | Al framework |
| Esempio | `json.dumps(dati)` | `@app.route("/")` + `home()` |

---

![libreria vs framework](./assets/libreria_vs_framework.png)

```python
# --- LIBRERIA: il nostro codice chiama la libreria ---
import json

# Siamo noi a decidere quando e come chiamare json.dumps
dati = {"task": "Studiare Flask", "completato": False}
testo_json = json.dumps(dati)
print(testo_json)


# --- FRAMEWORK: il framework chiama il nostro codice ---
from flask import Flask

app = Flask(__name__)

# Registriamo la funzione 'home' presso Flask tramite il decoratore @app.route.
# Non chiamiamo mai home() direttamente: sarà Flask a chiamarla quando un client visita "/"
@app.route("/")
def home():
    print("\n>>> Funzione home chiamata da Flask")
    return "Benvenuto nella Todo List"
```

### Domanda 2
Se scrivi `def saluta(): return "Ciao"` in un file Flask ma dimentichi di collegarla con `@app.route(...)`, cosa succede quando avvii il server e visiti il sito? Perché?

[Vai alla risposta](risposte.md#risposta-2)

---

## 3. Cos'è Flask: micro-framework

**Flask** è un **micro-framework** web per Python, rilasciato per la prima volta nel 2010 da Armin Ronacher (progetto Pallets).

Il termine **micro** non significa che Flask sia adatto solo a progetti piccoli, né che il codice debba stare in un solo file. Significa che Flask mantiene il suo **nucleo (core) piccolo ed estensibile**:

- **Cosa fa Flask di serie**:
  - Gestisce il **routing** (associare un URL a una funzione Python).
  - Gestisce **richieste e risposte** HTTP.
  - Integra un motore di **template** (Jinja2) per generare HTML dinamico.
  - Gestisce **cookie e sessioni** lato client.
  - Offre un **server di sviluppo** e un **debugger** integrato.

- **Cosa lascia fuori di proposito**:
  - Nessun **database** o **ORM** (*Object-Relational Mapping*) integrato.
  - Nessun sistema di **autenticazione** utenti integrato.
  - Nessun **pannello di amministrazione** automatico.
  - Nessun sistema di **validazione form** integrato.

---

## 4. Filosofia "micro": scelte esplicite vs *batteries-included*

Esistono due grandi filosofie nel mondo dei framework web:

1. **Batteries-included ("batterie incluse")**: il framework fornisce tutto subito (ORM, admin, autenticazione, form). È comodo se vuoi seguire esattamente le convenzioni del framework, ma può risultare rigido se hai esigenze diverse.
2. **Micro-framework (approccio Flask)**: il framework fornisce solo l'essenziale per il web. Quando ti serve un database, scegli tu quale libreria usare (es. `sqlite3` puro oppure `Flask-SQLAlchemy`). Quando ti servono form avanzate, aggiungi `Flask-WTF`.

Questa filosofia rende le scelte **esplicite**: sai sempre quali componenti ci sono nella tua app e perché li hai aggiunti.

---

## 5. Alternative a Flask: confronto sobrio

Flask non è l'unico framework web in Python. I tre più diffusi oggi sono **Flask**, **Django** e **FastAPI**.

| Caratteristica | Flask | Django | FastAPI |
|---|---|---|---|
| **Filosofia** | Micro-framework | Batteries-included | Moderno, basato su type hints e async |
| **Database / ORM** | Esterno (es. Flask-SQLAlchemy) | Integrato (Django ORM) | Esterno (es. SQLAlchemy) |
| **Admin panel** | Esterno | Integrato | Esterno |
| **Template HTML** | Integrato (Jinja2) | Integrato (Django Templates) | Opzionale (nasce per API JSON) |
| **Curva di apprendimento** | Bassa, graduale | Media/Alta (molte convenzioni) | Media (richiede async e type hints) |
| **Quando sceglierlo** | Siti web, API leggere, progetti didattici, controllo totale | Portali complessi, CMS, e-commerce con admin pronto | Microservizi e API JSON ad alte prestazioni |

### Domanda 3
Un'azienda deve costruire in tempi rapidi un portale interno con pannello di amministrazione, gestione utenti e tabelle su database relazionale senza voler scegliere librerie esterne una per una. Quale framework è più adatto tra Flask, Django e FastAPI?

[Vai alla risposta](risposte.md#risposta-3)

---

## 6. Installazione di Flask e creazione della cartella `todolist`

Prima di installare Flask, prepariamo la cartella del nostro progetto fil rouge (`todolist`). Ricordiamo (come già visto nei prerequisiti) di lavorare sempre dentro un **ambiente virtuale** (`venv`) attivo, così da isolare le librerie di questo progetto dal resto del sistema.

1. Crea la cartella `todolist` e spostati al suo interno:

```bash
# Crea la cartella del progetto Todo List
mkdir todolist
# Entra nella cartella appena creata
cd todolist
```

2. Con l'ambiente virtuale attivo, installa Flask usando `pip` (documentazione ufficiale: [Flask Installation](https://flask.palletsprojects.com/en/stable/installation/)):

```bash
# Installa Flask e le sue dipendenze nell'ambiente virtuale attivo
pip install flask
```

> **Nota**: il comando `pip install flask` scarica l'ultima versione stabile dal Python Package Index (PyPI).

---

## 7. Cosa si porta dietro Flask: le dipendenze

Quando esegui `pip install flask`, `pip` non installa un solo pacchetto, ma anche le librerie su cui Flask si appoggia. Puoi vederle tutte con `pip list`.

```bash
# Mostra tutti i pacchetti installati nell'ambiente virtuale corrente
pip list
```

Ecco i pacchetti principali installati insieme a Flask e il loro ruolo:

| Pacchetto | Ruolo | Documentazione ufficiale |
|---|---|---|
| **Werkzeug** | Il "motore" WSGI sotto Flask: gestisce richieste, risposte, routing e server di sviluppo | [Werkzeug Docs](https://werkzeug.palletsprojects.com/) |
| **Jinja2** | Il motore di template per generare pagine HTML dinamiche (lo useremo dal Cap. 6) | [Jinja2 Docs](https://jinja.palletsprojects.com/) |
| **Click** | Libreria per creare interfacce a riga di comando (alimenta il comando `flask run`, `flask --version`, ecc.) | [Click Docs](https://click.palletsprojects.com/) |
| **ItsDangerous** | Firma crittografica dei dati: protegge cookie e sessioni da manomissioni (Cap. 8) | [ItsDangerous Docs](https://itsdangerous.palletsprojects.com/) |
| **MarkupSafe** | Protegge l'HTML da attacchi XSS facendo l'escape automatico dei caratteri speciali | [MarkupSafe Docs](https://markupsafe.palletsprojects.com/) |
| **Blinker** | Supporto ai *signals* (eventi interni di Flask, per usi avanzati) | [Blinker Docs](https://blinker.readthedocs.io/) |

### Approfondimento: cos'è WSGI?
**WSGI** (*Web Server Gateway Interface*) è uno standard Python che definisce come un server web comunica con un'applicazione Python. Werkzeug implementa questo standard per conto di Flask.

---

## 8. Verificare l'installazione

Per assicurarci che Flask sia stato installato correttamente e sia pronto all'uso, usiamo due comandi:

1. **`flask --version`**: verifica che il comando `flask` sia disponibile nel terminale e mostra la versione di Flask, Python e Werkzeug.

```bash
# Verifica la versione di Flask, Python e Werkzeug
flask --version
```

2. **`pip show flask`**: mostra i metadati del pacchetto Flask, inclusa la riga `Requires:` con l'elenco delle dipendenze dirette.

```bash
# Mostra informazioni dettagliate sul pacchetto Flask e le sue dipendenze
pip show flask
```

![pip show flask](./assets/pip_show_flask.png)

### Domanda 4
Eseguendo `pip show flask`, in quale campo dell'output trovi l'elenco dei pacchetti da cui Flask dipende direttamente?

[Vai alla risposta](risposte.md#risposta-4)

---

## Riepilogo

1. Un **framework** ribalta il controllo rispetto a una **libreria**: è il framework a chiamare il nostro codice (*Inversion of Control*).
2. **Flask** è un **micro-framework**: gestisce routing, richieste/risposte, template e sessioni, lasciando allo sviluppatore la scelta di database, autenticazione e form.
3. Rispetto a **Django** (*batteries-included*) e **FastAPI** (focalizzato su API async e type hints), Flask offre semplicità, controllo esplicito e una curva di apprendimento graduale.
4. L'installazione avviene con `pip install flask` all'interno di un ambiente virtuale attivo nella cartella del progetto (`todolist`).
5. Flask si appoggia a librerie fondamentali del progetto Pallets: **Werkzeug** (motore HTTP/WSGI), **Jinja2** (template), **Click** (CLI), **ItsDangerous** (sicurezza cookie) e **MarkupSafe** (escape HTML).
6. L'installazione si verifica con `flask --version` e `pip show flask`.

### Domanda 5
Qual è la differenza principale tra la filosofia *batteries-included* di Django e la filosofia *micro* di Flask?

[Vai alla risposta](risposte.md#risposta-5)

---

## Errori comuni

### 1. Nominare un file `flask.py`
- **Sintomo**: eseguendo il programma compare `ImportError: cannot import name 'Flask' from partially initialized module 'flask'` oppure `AttributeError`.
- **Causato da**: Python cerca i moduli prima nella cartella corrente. Se esiste un file `flask.py`, `from flask import Flask` importa il tuo file invece della libreria installata.
- **Correzione**: rinomina il file (es. `app.py` o `main.py`) ed elimina eventuali cartelle `__pycache__` create.
- **Come riconoscerlo in futuro**: ogni volta che un `import` fallisce su un nome di libreria famosa, controlla di non aver chiamato un tuo file con lo stesso nome.

### 2. Aspettarsi da Flask ciò che offre Django
- **Sintomo**: cercare un comando per creare il pannello admin automatico o un ORM già pronto dentro Flask appena installato.
- **Causato da**: confusione tra micro-framework e framework *batteries-included*.
- **Correzione**: ricordare che in Flask queste funzionalità si aggiungono solo quando servono tramite estensioni dedicate (es. `Flask-SQLAlchemy` per il database, che vedremo nel Capitolo 10).
- **Come riconoscerlo in futuro**: se una funzionalità non riguarda direttamente HTTP, routing, template o sessioni, probabilmente in Flask richiede un'estensione o una libreria esterna.

---

## Per approfondire

- [Documentazione ufficiale di Flask — Installation](https://flask.palletsprojects.com/en/stable/installation/)
- [Documentazione ufficiale di Flask — Foreword (Perché "micro")](https://flask.palletsprojects.com/en/stable/foreword/)
- [Documentazione ufficiale di Werkzeug](https://werkzeug.palletsprojects.com/)
- [Documentazione ufficiale di Jinja2](https://jinja.palletsprojects.com/)
- [Documentazione ufficiale di Click](https://click.palletsprojects.com/)
- [Documentazione ufficiale di Django](https://docs.djangoproject.com/)
- [Documentazione ufficiale di FastAPI](https://fastapi.tiangolo.com/)

---

## Cosa fare ora?

- **Crea e configura il setup per continuare.** 

- **Capitolo successivo:** [La prima app](../3_primo_server/teoria.md)
