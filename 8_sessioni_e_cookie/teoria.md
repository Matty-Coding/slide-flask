# Cookie, sessioni e stato

## Introduzione

Nel capitolo precedente abbiamo usato `flash()` per far sopravvivere un messaggio tra una `POST` e il successivo `redirect`. Se però chiudi la pagina o visiti un altro indirizzo della Todo List, il server sembra dimenticare tutto di te: che tema preferisci (chiaro o scuro), se vuoi nascondere i task già completati o quante volte hai visitato l'app. In questo capitolo capiamo come superare in modo controllato la natura **stateless** di HTTP usando **cookie** e **`session`** di Flask, comprendendo a fondo come funziona la firma crittografica, quali attributi di sicurezza impostare e cosa **non** salvare mai in sessione.

---

## Richiamo dai capitoli precedenti

- **Capitolo 1**: il protocollo **HTTP è stateless** (senza stato): ogni richiesta è isolata e il server non ricorda automaticamente chi ha inviato la richiesta precedente.
- **Capitolo 5**: abbiamo visto `resp.set_cookie(...)` (che invia l'header `Set-Cookie`) e `request.cookies.get(...)` (che legge l'header `Cookie`).
- **Capitolo 7**: abbiamo impostato `app.secret_key` perché `flash()` si appoggia internamente alla sessione di Flask.

---

## 1. Recap: HTTP è *stateless*, perché serve ricordare l'utente

Ogni volta che un browser chiede `/` e poi `/nuova`, per il server HTTP sono due sconosciuti distinti, come un cameriere che dimentica a quale tavolo ha appena portato l'acqua.

Per costruire applicazioni utili — dalla semplice preferenza di visualizzazione nella **Todo List** (tema chiaro/scuro, filtro per nascondere i task completati) fino al carrello di un e-commerce o al login degli utenti (Capitolo 12) — il server ha bisogno di riconoscere le richieste provenienti dallo **stesso browser** nel tempo.

Il meccanismo fondamentale con cui il web aggiunge memoria sopra HTTP sono i **cookie**.

```python
# File: app.py — meccanismo base Set-Cookie (risposta) -> Cookie (richiesta successiva)
from flask import Flask, make_response, request

app = Flask(__name__)


@app.route("/salva-nome")
def salva_nome():
    # Il server risponde allegando l'header HTTP: Set-Cookie: nome=Mario; Path=/
    resp = make_response("<p>Cookie salvato! Ora visita /chi-sono</p>")
    resp.set_cookie("nome", "Mario")
    return resp


@app.route("/chi-sono")
def chi_sono():
    # Alle richieste successive il browser invia automaticamente l'header: Cookie: nome=Mario
    nome = request.cookies.get("nome", "Sconosciuto")
    return f"<p>Il browser ha inviato il cookie nome = {nome}</p>"
```

---

## 2. Cookie: cosa sono e attributi (`HttpOnly`, `Secure`, `SameSite`, `Max-Age`)

Un **cookie** è una piccola coppia `chiave=valore` che il server chiede al browser di conservare (tramite `Set-Cookie`) e che il browser rispedisce automaticamente nell'header `Cookie` a ogni richiesta successiva verso quel sito.

Oltre al nome e al valore, un cookie possiede **attributi di sicurezza e durata** fondamentali:

| Attributo | Cosa controlla | Perché è importante | Valore tipico consigliato |
|---|---|---|---|
| **`HttpOnly`** | Nasconde il cookie a JavaScript (`document.cookie`) | Anche in caso di attacco XSS, uno script malevolo non può rubare il cookie | `True` (sempre per cookie di sessione) |
| **`Secure`** | Il browser invia il cookie **solo su HTTPS** | Impedisce che il cookie viaggi in chiaro su reti Wi-Fi pubbliche | `True` in produzione (`HTTPS`); `False` in locale (`http://127.0.0.1`) |
| **`SameSite`** | Controlla se inviare il cookie quando la richiesta parte da un **altro sito** | Prima barriera difensiva contro gli attacchi **CSRF** | `'Lax'` (permette link normali, blocca `POST` cross-site) o `'Strict'` |
| **`Max-Age`** / `Expires` | Durata di vita del cookie (in secondi) | Se omesso, è un *session cookie* del browser (sparisce alla chiusura del browser) | Es. `max_age=3600` (1 ora) oppure `60*60*24*30` (30 giorni) |


```python
# File: app.py — impostare un cookie con attributi di sicurezza espliciti
from flask import Flask, make_response

app = Flask(__name__)


@app.route("/cookie-sicuro")
def cookie_sicuro():
    resp = make_response("<p>Cookie impostato con HttpOnly e SameSite=Lax</p>")
    resp.set_cookie(
        "preferenza",
        "compatto",
        max_age=60 * 60 * 24 * 7,  # Dura 7 giorni (in secondi)
        httponly=True,             # Inaccessibile da JavaScript (document.cookie)
        samesite="Lax",            # Protegge dai POST provenienti da siti esterni
        secure=False,              # Mettere True in produzione quando c'è HTTPS
    )
    return resp
```

---

## 3. `session` di Flask: cookie firmato (NON cifrato!) e `SECRET_KEY`

Usare `request.cookies` e `set_cookie` direttamente ha un enorme difetto se vogliamo fidarci dei dati: **l'utente può aprire i DevTools del browser e cambiare a mano `nome=Mario` in `nome=Admin`**!

Flask risolve questo problema con l'oggetto **`session`** (documentazione ufficiale: [Sessions](https://flask.palletsprojects.com/en/stable/quickstart/#sessions)):
- Si usa esattamente come un dizionario Python (`session["tema"] = "scuro"`).
- Flask salva il contenuto della `session` **dentro un cookie chiamato `session`** sul browser dell'utente, ma lo **firma crittograficamente** usando la libreria *ItsDangerous* e la **`SECRET_KEY`** dell'app (`app.secret_key` o `app.config["SECRET_KEY"]`).

```python
# File: app.py — impostazione di SECRET_KEY e scrittura in session
import os
from flask import Flask, session

app = Flask(__name__)
# In produzione va letta da una variabile d'ambiente, mai lasciata hard-coded nel repo!
app.secret_key = os.environ.get("SECRET_KEY", "chiave-solo-per-sviluppo-locale")


@app.route("/scuro")
def tema_scuro():
    # Salva una preferenza nel dizionario firmato della sessione
    session["tema"] = "scuro"
    return "<p>Tema scuro salvato in sessione.</p>"
```

### Attenzione fondamentale: firmato NON significa cifrato!
Questo è uno dei punti più fraintesi in assoluto:
- **Firmato** significa **a prova di manomissione**: se l'utente modifica anche un solo carattere del cookie nei DevTools, la firma non combacia più e Flask scarta il cookie.
- **NON cifrato** significa che **chiunque può leggere il contenuto**! Il cookie di sessione è solo JSON codificato in **Base64** (eventualmente compresso con `zlib` se lungo, nel qual caso inizia con un punto `.`), seguito dal timestamp e dalla firma separati da punti (`.`).

```python
# Esempio dimostrativo (eseguibile nel terminale Python) per vedere cosa c'è nel cookie 'session'
# Sostituisci VALORE_COOKIE con quello copiato dai DevTools (Application -> Cookies -> session)
import base64
import zlib

valore_cookie = "eyJ0ZW1hIjoic2N1cm8ifQ.Z0abcA.firma_esempio"  # Esempio per {"tema": "scuro"}

# Se il cookie inizia con '.', il payload è stato compresso con zlib prima del Base64
compresso = valore_cookie.startswith(".")
parte_dati = valore_cookie.lstrip(".").split(".")[0]

# Aggiunge il padding '=' mancante richiesto da base64 in Python
padding = "=" * (-len(parte_dati) % 4)
byte_decodificati = base64.urlsafe_b64decode(parte_dati + padding)

if compresso:
    byte_decodificati = zlib.decompress(byte_decodificati)

print("Contenuto leggibile della sessione:", byte_decodificati.decode("utf-8"))
```

### Cosa succede se cambia la `SECRET_KEY`?
Se riavvii il server cambiando `app.secret_key` con un'altra stringa:
- Tutti i cookie `session` già salvati nei browser degli utenti **non superano più la verifica della firma**.
- Flask **non** va in crash: semplicemente **scarta** il vecchio cookie non valido e presenta all'utente una `session` nuova e vuota. Ecco perché in produzione la `SECRET_KEY` deve essere **segreta, casuale e stabile** (non generata a caso a ogni riavvio con `os.urandom`, altrimenti tutti gli utenti verrebbero disconnessi a ogni riavvio!).

```python
# Esempio dimostrativo: riavvia il server cambiando la chiave per osservare la perdita della sessione
from flask import Flask, session

app = Flask(__name__)
# Prova a impostare "chiave-A", visitare /tema, poi cambiare in "chiave-B", riavviare e visitare /leggi
app.secret_key = "chiave-A"


@app.route("/tema")
def imposta():
    session["tema"] = "scuro"
    return "Tema impostato a scuro"


@app.route("/leggi")
def leggi():
    # Dopo il cambio chiave a "chiave-B", questo stamperà "chiaro" (il vecchio cookie è stato scartato)
    return f"Tema attuale: {session.get('tema', 'chiaro')}"
```

### Domanda 1
Un collega ti dice: *"Ho salvato la password del database dentro `session['db_pass']` in Flask, tanto è al sicuro nei cookie firmati!"*. Perché ha torto e quale rischio corre?

[Vai alla risposta](risposte.md#risposta-1)

---

## 4. Leggere, scrivere, svuotare la sessione e `session.permanent`

Ecco tutte le operazioni quotidiane su `session` (ricordando che è un *proxy di contesto* come `request`, quindi accessibile solo dentro una richiesta):

| Operazione | Codice Python | Effetto |
|---|---|---|
| Scrivere / aggiornare | `session["tema"] = "scuro"` | Aggiunge o modifica la chiave nella sessione |
| Leggere in sicurezza | `session.get("tema", "chiaro")` | Restituisce `"chiaro"` se `"tema"` non è in sessione |
| Controllare presenza | `"tema" in session` | Restituisce `True` o `False` |
| Rimuovere una chiave | `session.pop("tema", None)` | Elimina solo `"tema"` senza errore se assente |
| Svuotare tutto | `session.clear()` | Cancella tutte le chiavi e ripulisce il cookie `session` |
| Durata persistente | `session.permanent = True` | Mantiene il cookie anche dopo la chiusura del browser (default: 31 giorni) |

> **Nota tecnica su `session.permanent`**: di default `session.permanent` è `False` (il cookie sparisce quando chiudi il browser). Impostando `session.permanent = True`, la durata è regolata da `app.config["PERMANENT_SESSION_LIFETIME"]` (di default `timedelta(days=31)` secondo la documentazione ufficiale di Flask).  
> Inoltre, se modifichi sul posto un oggetto mutabile dentro la sessione (es. `session["ids"].append(4)`), Flask potrebbe non accorgersi della modifica: devi aggiungere `session.modified = True` (oppure riassegnare la lista).

```python
# Route per azzerare tutte le preferenze salvate in sessione
@app.route("/reset", methods=["POST"])
def reset_preferenze():
    # Svuota il dizionario di sessione: Flask invierà Set-Cookie per azzerarlo nel browser
    session.clear()
    return redirect(url_for("index"))
```

### Domanda 2
Qual è la differenza pratica per l'utente tra lasciare `session.permanent = False` (default) e impostare `session.permanent = True` quando salva il tema scuro?

[Vai alla risposta](risposte.md#risposta-2)

---

## 5. Cosa NON mettere nella sessione

Poiché la `session` predefinita di Flask è un **cookie JSON firmato nel browser**:
1. **MAI dati segreti o password**: chiunque può decodificarli in Base64.
2. **MAI oggetti Python non serializzabili in JSON**: solo `str`, `int`, `float`, `bool`, `list`, `dict`, `None`. Inserire un `set`, una funzione o un'istanza di classe propria genera `TypeError`.
3. **MAI troppi dati (liste lunghe o testi enormi)**: i cookie hanno un limite massimo di circa **4 KB** (4096 byte) e vengono trasmessi **a ogni singola richiesta HTTP** (anche per scaricare un file CSS!). Nella Todo List, salva in sessione solo preferenze piccole (es. `"tema": "scuro"`, `"nascondi_completati": True`), **mai** l'intera lista dei task!

---

## 6. Session lato client vs lato server: confronto concettuale

Esistono due grandi architetture per gestire le sessioni sul web:

| Caratteristica | Sessione lato client *(default di Flask)* | Sessione lato server *(es. Redis, DB + `Flask-Session`)* |
|---|---|---|
| **Dove stanno i dati** | Direttamente nel cookie del browser (firmato con `SECRET_KEY`) | Sul server (database o Redis); nel cookie viaggia solo un **Session ID** casuale |
| **Visibilità dei dati** | Leggibili dal client (Base64), non modificabili | Totalmente invisibili al client |
| **Dimensione massima** | ~4 KB (limite dei cookie) | Praticamente illimitata |
| **Traffico di rete** | Tutti i dati viaggiano in ogni richiesta | Viaggia solo un piccolo ID |
| **Revoca immediata dal server** | Difficile (il cookie resta valido fino a scadenza finché non cambia la chiave) | Immediata (basta cancellare il record sul server) |
| **Semplicità** | Zero infrastruttura extra | Richiede uno storage condiviso (es. Redis) se hai più server |


```python
# Esempio concettuale:
# - Sessione lato client (Flask di default): il cookie contiene {"tema": "scuro"} + firma.
# - Sessione lato server: il cookie contiene solo "sid=9f8a7b...", e {"tema": "scuro"} sta su Redis/DB.
```

### Domanda 3
Stai sviluppando un sito in cui l'amministratore deve poter disconnettere con un clic un utente specifico invalidando subito la sua sessione dal server, e in più vuoi salvare 50 KB di dati di bozza nella sessione. Quale modello è adatto (lato client o lato server) e perché?

[Vai alla risposta](risposte.md#risposta-3)

---

## 7. Esempio guida: preferenza tema e filtro nella Todo List (con `base.html`)

Un grande vantaggio di Flask: **l'oggetto `session` è disponibile automaticamente in tutti i template Jinja2**, senza doverlo passare ogni volta a `render_template(...)`!

Applichiamolo subito all'**esempio guida** del capitolo nella nostra **Todo List**: salviamo in `session` la preferenza del **tema** (`"chiaro"` o `"scuro"`) e la scelta **"nascondi completati"**, leggendo il tema direttamente in `templates/base.html` per applicare una classe CSS base al `<body>`.

```python
# File: app.py — esempio guida completo del Capitolo 8
import os
from datetime import timedelta
from flask import Flask, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "chiave-sviluppo-todolist")
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=7)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

TASKS = [
    {"id": 1, "titolo": "Capire i cookie HttpOnly", "completato": True},
    {"id": 2, "titolo": "Usare session per il tema", "completato": False},
    {"id": 3, "titolo": "Aggiungere route /reset", "completato": False},
]


@app.route("/")
def index():
    # Legge la preferenza 'nascondi_completati' dalla sessione (default False)
    nascondi = session.get("nascondi_completati", False)
    if nascondi:
        visibili = [t for t in TASKS if not t["completato"]]
    else:
        visibili = TASKS
    return render_template("index.html", tasks=visibili, nascondi=nascondi)


@app.route("/preferenze", methods=["POST"])
def salva_preferenze():
    # Rende la sessione persistente (dura 7 giorni grazie a PERMANENT_SESSION_LIFETIME)
    session.permanent = True
    # Salva il tema scelto ('chiaro' o 'scuro') e il checkbox booleano
    tema = request.form.get("tema", "chiaro")
    session["tema"] = tema if tema in ("chiaro", "scuro") else "chiaro"
    session["nascondi_completati"] = "nascondi" in request.form
    return redirect(url_for("index"))


@app.route("/reset", methods=["POST"])
def reset():
    # Svuota completamente la sessione riportando tutto ai valori predefiniti
    session.clear()
    return redirect(url_for("index"))
```

```html
<!-- File: templates/base.html — legge session.get('tema', 'chiaro') direttamente in Jinja -->
<!doctype html>
<html lang="it">
<head>
    <meta charset="utf-8">
    <title>{% block titolo %}Todo List{% endblock %}</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
{# Flask rende 'session' disponibile automaticamente in ogni template #}
<body class="tema-{{ session.get('tema', 'chiaro') }}">
    <header>
        <h1>Todo List</h1>
    </header>
    <main>
        {% block contenuto %}{% endblock %}
    </main>
</body>
</html>
```

```html
<!-- File: templates/index.html -->
{% extends "base.html" %}

{% block contenuto %}
    {# Form POST per salvare tema e filtro in sessione #}
    <form action="{{ url_for('salva_preferenze') }}" method="post">
        <label for="tema">Tema:</label>
        <select id="tema" name="tema">
            <option value="chiaro" {% if session.get('tema', 'chiaro') == 'chiaro' %}selected{% endif %}>Chiaro</option>
            <option value="scuro" {% if session.get('tema') == 'scuro' %}selected{% endif %}>Scuro</option>
        </select>

        <label>
            <input type="checkbox" name="nascondi" {% if nascondi %}checked{% endif %}>
            Nascondi task completati
        </label>

        <button type="submit">Salva preferenze</button>
    </form>

    {# Form POST separata per svuotare la sessione #}
    <form action="{{ url_for('reset') }}" method="post">
        <button type="submit">Ripristina preferenze (Reset)</button>
    </form>

    <ul>
    {% for task in tasks %}
        <li>#{{ task.id }} — {{ task.titolo }} ({% if task.completato %}Fatto{% else %}Da fare{% endif %})</li>
    {% else %}
        <li>Nessun task da mostrare.</li>
    {% endfor %}
    </ul>
{% endblock %}
```

```css
/* File: static/style.css — solo layout base senza variabili CSS né framework */
body {
    font-family: sans-serif;
    max-width: 720px;
    margin: 24px auto;
    padding: 0 16px;
}

body.tema-chiaro {
    background-color: #ffffff;
    color: #222222;
}

body.tema-scuro {
    background-color: #222222;
    color: #f5f5f5;
}
```

---

## Riepilogo

1. I **cookie** superano la natura *stateless* di HTTP viaggiando tra `Set-Cookie` (server → client) e `Cookie` (client → server).
2. Gli attributi **`HttpOnly`**, **`Secure`**, **`SameSite`** e **`Max-Age`** proteggono i cookie da XSS, intercettazioni, CSRF e ne regolano la scadenza.
3. La **`session`** di Flask è un **cookie firmato** con `SECRET_KEY` (a prova di manomissione), **non cifrato** (leggibile in Base64).
4. Si legge con `session.get(...)`, si scrive con `session[...] = ...`, si svuota con `session.clear()`, e si rende duratura con `session.permanent = True`.
5. Non inserire **mai** dati segreti, oggetti non JSON-serializzabili o dati grandi (> ~4 KB) in `session`.
6. Le sessioni lato server salvano i dati su DB/Redis lasciando nel cookie solo un ID; Flask usa di default sessioni lato client firmate.
7. `session` è accessibile automaticamente in tutti i template Jinja2 (es. `session.get('tema', 'chiaro')` in `base.html`).

### Domanda 4
In `templates/base.html` abbiamo scritto `class="tema-{{ session.get('tema', 'chiaro') }}"` senza passare `session` dentro `render_template("index.html", ...)`. Perché funziona comunque? E cosa succede se un nuovo utente non ha mai visitato `/preferenze`?

[Vai alla risposta](risposte.md#risposta-4)

---

## Errori comuni

### 1. Lasciare `SECRET_KEY` hard-coded nel repository
- **Sintomo**: nel codice sorgente pubblico (es. su GitHub) compare una riga fissa come `app.secret_key = "super-segreta-123"`.
- **Causato da**: **Pericolo** — aver scritto la chiave reale direttamente nel codice invece di caricarla dall'ambiente del server. Chiunque veda quella stringa può generare cookie di sessione falsi firmati validamente e impersonare qualunque utente.
- **Correzione**: carica sempre la chiave da variabile d'ambiente (`os.environ.get("SECRET_KEY", ...)` solo per fallback locale di sviluppo, e mai riusare la stringa di sviluppo in produzione).
- **Come riconoscerlo in futuro**: prima di fare un `git commit`, controlla sempre che nessuna password o `SECRET_KEY` di produzione sia scritta in chiaro nei file `.py`.

### 2. Credere che il contenuto della `session` sia segreto
- **Sintomo**: salvare token privati, codici riservati o dati personali sensibili dentro `session["segreto"]` pensando che il browser non possa leggerli.
- **Causato da**: **Pericolo** — confondere **firma digitale** (*integrity*: garantisce che nessuno l'ha modificata) con **cifratura** (*confidentiality*: nasconde il contenuto). La sessione di Flask è codificata in Base64 leggibile da chiunque.
- **Correzione**: salva in `session` solo identificativi non sensibili (es. `user_id`, `tema`) e tieni i dati riservati sul server/database.
- **Come riconoscerlo in futuro**: ricordati sempre che tutto ciò che metti in `session` può essere letto dall'utente con una semplice decodifica Base64.

### 3. Mettere oggetti non serializzabili in `session`
- **Sintomo**: appena imposti un valore in sessione, Flask solleva **`TypeError: Object of type ... is not JSON serializable`**.
- **Causato da**: aver inserito nella `session` un `set`, un oggetto personalizzato (es. un'istanza di una classe `Task`) o un altro tipo che JSON non supporta.
- **Correzione**: converti i dati in tipi JSON standard (`str`, `int`, `float`, `bool`, `list`, `dict`) prima di salvarli in `session`.
- **Come riconoscerlo in futuro**: se leggi `not JSON serializable` nel traceback, controlla esattamente cosa stai assegnando a `session[...]`.

---

## Per approfondire

- [Documentazione ufficiale di Flask — Quickstart: Sessions](https://flask.palletsprojects.com/en/stable/quickstart/#sessions)
- [Documentazione ufficiale di Flask — Configuration (`SECRET_KEY`, `SESSION_COOKIE_*`, `PERMANENT_SESSION_LIFETIME`)](https://flask.palletsprojects.com/en/stable/config/#SECRET_KEY)
- [Documentazione ufficiale di Flask — API: `session` & `SessionInterface`](https://flask.palletsprojects.com/en/stable/api/#flask.session)
- [MDN Web Docs — Using HTTP cookies (`HttpOnly`, `Secure`, `SameSite`)](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies)

---

## Cosa fare ora?

- **Esercizi:** [Esercizi](esercizi.md)
- [Configurazione e architettura: factory e blueprint](../9_struttura_progetto/teoria.md)
