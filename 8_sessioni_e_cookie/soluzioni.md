# Soluzioni degli esercizi

## Soluzione 1

1. **Comandi con `curl` per generare e ispezionare il cookie `session`**:

```bash
# Prima visita: riceve Set-Cookie: session=...; HttpOnly; Path=/ e lo salva in cookies.txt
curl -i -c cookies.txt -b cookies.txt http://127.0.0.1:5000/visita

# Seconda visita: invia cookies.txt e aggiorna visite a 2
curl -i -c cookies.txt -b cookies.txt http://127.0.0.1:5000/visita
```

2. **Script `decodifica_cookie.py`** per decodificare la prima parte del cookie `session`:

```python
# File: decodifica_cookie.py
import base64
import json
import zlib

# Incolla qui il valore del cookie 'session' copiato da DevTools o da cookies.txt
valore_cookie = input("Incolla il valore del cookie session: ").strip()

# Se il cookie inizia con '.', Flask/ItsDangerous ha compresso il JSON con zlib
compresso = valore_cookie.startswith(".")
# La prima parte prima del separatore '.' contiene i dati codificati
parte_dati = valore_cookie.lstrip(".").split(".")[0]

# Aggiunge il padding '=' necessario per urlsafe_b64decode
padding = "=" * (-len(parte_dati) % 4)
byte_grezzi = base64.urlsafe_b64decode(parte_dati + padding)

if compresso:
    byte_grezzi = zlib.decompress(byte_grezzi)

# Converte in stringa e analizza il JSON per mostrarlo formattato
testo_json = byte_grezzi.decode("utf-8")
print("Contenuto grezzo:", testo_json)
print("Dizionario decodificato:", json.loads(testo_json))
```

Vedrai stampato qualcosa come `{"tema": "scuro", "visite": 2}`: questo dimostra concretamente che il cookie di sessione è **leggibile** da chiunque (firmato, non cifrato).

[Torna all'esercizio](esercizi.md#esercizio-1)

---

## Soluzione 2

Codice di `app.py` con `/visita` e `/stato`:

```python
# File: app.py
from flask import Flask, session

app = Flask(__name__)
# Passo 1: avvia con "prima-chiave"; Passo 3: cambia in "seconda-chiave"
app.secret_key = "prima-chiave"


@app.route("/visita")
def visita():
    visite = session.get("visite", 0) + 1
    session["visite"] = visite
    session["tema"] = "scuro"
    return f"<h1>Visita numero {visite}</h1>"


@app.route("/stato")
def stato():
    tema = session.get("tema", "chiaro")
    visite = session.get("visite", 0)
    return f"<p>Tema: {tema}, Visite: {visite}</p>"
```

Sequenza di test con `curl`:

```bash
# Con secret_key = "prima-chiave":
curl -c cookies.txt -b cookies.txt http://127.0.0.1:5000/visita
curl -c cookies.txt -b cookies.txt http://127.0.0.1:5000/visita
curl -b cookies.txt http://127.0.0.1:5000/stato   # Stampa: Tema: scuro, Visite: 2

# Ora cambia app.secret_key = "seconda-chiave", salva il file e ripeti solo /stato:
curl -b cookies.txt http://127.0.0.1:5000/stato   # Stampa: Tema: chiaro, Visite: 0
```

**Spiegazione**: il cookie generato con `"prima-chiave"` porta una firma calcolata su quella chiave. Quando il server viene riavviato con `"seconda-chiave"`, Werkzeug/ItsDangerous ricalcola la firma attesa e scopre che non combacia con quella ricevuta dal browser. Per sicurezza, Flask non genera un errore `500`, ma **scarta silenziosamente** il vecchio cookie non valido e tratta la richiesta come se arrivasse da una nuova sessione vuota (`chiaro`, `0`).

[Torna all'esercizio](esercizi.md#esercizio-2)

---

## Soluzione 3

1. **File `app.py`**:

```python
# File: app.py
import os
from datetime import timedelta
from flask import Flask, redirect, render_template, request, session, url_for

app = Flask(__name__)
# Legge SECRET_KEY dall'ambiente con fallback sicuro solo per sviluppo locale
app.secret_key = os.environ.get("SECRET_KEY", "dev-todolist")
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=7)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

TASKS = [
    {"id": 1, "titolo": "Capire cookie e sessioni", "completato": True},
    {"id": 2, "titolo": "Applicare tema scuro in base.html", "completato": False},
    {"id": 3, "titolo": "Testare route /reset", "completato": False},
]


@app.route("/")
def index():
    # Legge la preferenza booleana dalla sessione
    nascondi = session.get("nascondi_completati", False)
    if nascondi:
        visibili = [t for t in TASKS if not t["completato"]]
    else:
        visibili = TASKS
    return render_template("index.html", tasks=visibili, nascondi=nascondi)


@app.route("/preferenze", methods=["POST"])
def preferenze():
    # Rende la sessione permanente per 7 giorni
    session.permanent = True
    tema = request.form.get("tema", "chiaro")
    session["tema"] = tema if tema in ("chiaro", "scuro") else "chiaro"
    session["nascondi_completati"] = "nascondi" in request.form
    return redirect(url_for("index"))


@app.route("/reset", methods=["POST"])
def reset():
    # Svuota tutta la sessione riportando tema e filtri al default
    session.clear()
    return redirect(url_for("index"))
```

2. **File `templates/base.html`**:

```html
<!-- File: templates/base.html -->
<!doctype html>
<html lang="it">
<head>
    <meta charset="utf-8">
    <title>{% block titolo %}Todo List{% endblock %}</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
{# Legge 'session' direttamente in Jinja2 per applicare la classe CSS del tema #}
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

3. **File `templates/index.html`**:

```html
<!-- File: templates/index.html -->
{% extends "base.html" %}

{% block contenuto %}
    {# Form POST per salvare tema e filtro in sessione #}
    <form action="{{ url_for('preferenze') }}" method="post">
        <label for="tema">Tema:</label>
        <select id="tema" name="tema">
            <option value="chiaro" {% if session.get('tema', 'chiaro') == 'chiaro' %}selected{% endif %}>Chiaro</option>
            <option value="scuro" {% if session.get('tema') == 'scuro' %}selected{% endif %}>Scuro</option>
        </select>

        <label>
            <input type="checkbox" name="nascondi" {% if nascondi %}checked{% endif %}>
            Nascondi completati
        </label>

        <button type="submit">Salva preferenze</button>
    </form>

    <form action="{{ url_for('reset') }}" method="post">
        <button type="submit">Ripristina predefiniti</button>
    </form>

    <ul>
    {% for task in tasks %}
        <li>#{{ task.id }} — {{ task.titolo }} ({% if task.completato %}Completato{% else %}Da fare{% endif %})</li>
    {% else %}
        <li>Nessun task visibile.</li>
    {% endfor %}
    </ul>
{% endblock %}
```

4. **File `static/style.css`** (solo layout e colori base):

```css
/* File: static/style.css */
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

[Torna all'esercizio](esercizi.md#esercizio-3)

---

## Soluzione 4

1. **Analisi dei 4 errori nel file originale**:
   - **Errore 1 (`secret_key = "12345"` hard-coded)**: chiave debole e visibile nel codice sorgente; chiunque la legga può firmare cookie falsi. Inoltre mancano le impostazioni di sicurezza esplicite `SESSION_COOKIE_HTTPONLY` e `SESSION_COOKIE_SAMESITE`.
   - **Errore 2 (`session["password_segreta"]`)**: la sessione di Flask è codificata in Base64 leggibile da chiunque, non cifrata. Salvare password dentro `session` le espone in chiaro sul browser.
   - **Errore 3 (`set` in sessione)**: `{"lavoro", "casa"}` è un `set` Python, non serializzabile in JSON: solleva `TypeError: Object of type set is not JSON serializable`. Anche `date` andrebbe convertito in stringa ISO (`isoformat()`) per avere dati JSON puliti e controllabili.
   - **Errore 4 (`session["note"].append(...)` senza `session.modified = True`)**: modificando una lista *in-place*, Flask non rileva che il dizionario `session` è cambiato e **non salva** la nuova nota nel cookie di risposta!

2. **Codice rifattorizzato e sicuro (`app.py`)**:

```python
# File: app.py (versione rifattorizzata e corretta)
import os
from datetime import date
from flask import Flask, redirect, session, url_for

app = Flask(__name__)
# Carica la chiave da variabile d'ambiente (fallback solo per sviluppo locale)
app.secret_key = os.environ.get("SECRET_KEY", "chiave-sviluppo-locale")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


@app.route("/login-finto")
def login_finto():
    # Salva solo dati non sensibili e serializzabili in JSON (niente password, niente set)
    session["utente"] = "mario"
    session["etichette"] = ["lavoro", "casa"]
    session["ultimo_accesso"] = date.today().isoformat()
    return "Dati sicuri salvati in sessione."


@app.route("/aggiungi-nota/<testo>", methods=["POST"])
def aggiungi_nota(testo):
    if "note" not in session:
        session["note"] = []
    # Modifica la lista in-place e segnala esplicitamente a Flask che la sessione è cambiata
    session["note"].append(testo)
    session.modified = True
    return f"Note attuali: {session['note']}"


@app.route("/reset", methods=["POST"])
def reset():
    # Svuota in modo pulito tutta la sessione
    session.clear()
    return redirect(url_for("login_finto"))
```

[Torna all'esercizio](esercizi.md#esercizio-4)
