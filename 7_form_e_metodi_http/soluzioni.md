# Soluzioni degli esercizi

## Soluzione 1

1. **Comportamento prima della correzione**:
   Con `return render_template("elenco.html", tasks=tasks)` dopo la `POST`, l'URL nella barra rimane `/nuova`. Premendo F5, il browser avvisa *"Conferma reinvio modulo"* e, se confermi, invia una seconda `POST /nuova` creando una copia identica del task (visibile nei log del terminale come due righe `"POST /nuova HTTP/1.1" 200 -`).

2. **Codice corretto con pattern PRG e `flash()`**:

```python
# File: app.py (corretto con PRG e flash)
from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__)
# Chiave richiesta da Flask per firmare la sessione usata da flash()
app.secret_key = "chiave-sviluppo-locale"

tasks = []


@app.route("/")
def elenco():
    return render_template("elenco.html", tasks=tasks)


@app.route("/nuova", methods=["GET", "POST"])
def nuova():
    if request.method == "POST":
        titolo = request.form.get("titolo", "").strip()
        if titolo:
            tasks.append({"titolo": titolo, "completato": False})
            # Registra un messaggio flash che sopravviverà al redirect
            flash("Task aggiunto!", "success")
            # Pattern PRG: risponde 302 verso la route elenco (GET)
            return redirect(url_for("elenco"))
    return render_template("nuova.html")
```

```html
<!-- File: templates/elenco.html (con lettura dei messaggi flash) -->
<!doctype html>
<html lang="it">
<head><meta charset="utf-8"><title>Todo List</title></head>
<body>
    <h1>Todo List</h1>

    {# Legge i messaggi flash e li rimuove dopo averli mostrati #}
    {% with messages = get_flashed_messages(with_categories=true) %}
        {% if messages %}
            <ul>
            {% for categoria, messaggio in messages %}
                <li>[{{ categoria }}] {{ messaggio }}</li>
            {% endfor %}
            </ul>
        {% endif %}
    {% endwith %}

    <p><a href="{{ url_for('nuova') }}">Aggiungi task</a></p>
    <ul>
    {% for task in tasks %}
        <li>{{ loop.index }}. {{ task.titolo }}</li>
    {% else %}
        <li>Nessun task</li>
    {% endfor %}
    </ul>
</body>
</html>
```

Ora nei log del terminale vedrai `POST /nuova -> 302` seguito subito da `GET / -> 200`; premendo F5 verrà eseguita solo `GET /` senza alcun duplicato.

[Torna all'esercizio](esercizi.md#esercizio-1)

---

## Soluzione 2

1. **File `app.py`** con validazione su lunghezza minima, massima e `scadenza`:

```python
# File: app.py
from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = "chiave-sviluppo-locale"

tasks = []


@app.route("/")
def elenco():
    return render_template("elenco.html", tasks=tasks)


@app.route("/nuova", methods=["GET", "POST"])
def nuova():
    if request.method == "POST":
        titolo = request.form.get("titolo", "").strip()
        scadenza = request.form.get("scadenza", "").strip()

        # Validazione lato server con messaggi specifici per ogni caso
        if not titolo:
            errore = "Il titolo è obbligatorio."
        elif len(titolo) < 3:
            errore = "Il titolo deve contenere almeno 3 caratteri."
        elif len(titolo) > 50:
            errore = "Il titolo non può superare i 50 caratteri."
        elif len(scadenza) > 20:
            errore = "La scadenza non può superare i 20 caratteri."
        else:
            tasks.append({"titolo": titolo, "scadenza": scadenza, "completato": False})
            flash("Task aggiunto!", "success")
            return redirect(url_for("elenco"))

        # In caso di errore, ri-renderizza mantenendo i valori già inseriti
        return render_template(
            "nuova.html",
            errore=errore,
            titolo=titolo,
            scadenza=scadenza,
        )

    return render_template("nuova.html")
```

2. **File `templates/nuova.html`** con `value="..."` preservato su errore:

```html
<!-- File: templates/nuova.html -->
<!doctype html>
<html lang="it">
<head><meta charset="utf-8"><title>Nuovo task</title></head>
<body>
    <h1>Nuovo task</h1>

    {% if errore %}
        <p><strong>Errore:</strong> {{ errore }}</p>
    {% endif %}

    <form action="{{ url_for('nuova') }}" method="post">
        <div>
            <label for="titolo">Titolo:</label>
            {# Mantiene il testo digitato se la validazione fallisce #}
            <input id="titolo" type="text" name="titolo" value="{{ titolo|default('') }}">
        </div>
        <div>
            <label for="scadenza">Scadenza (opzionale):</label>
            <input id="scadenza" type="text" name="scadenza" value="{{ scadenza|default('') }}">
        </div>
        <button type="submit">Salva</button>
    </form>
</body>
</html>
```

3. **Test con `curl`** (aggiramento della form browser):

```bash
# Invia titolo troppo corto ('ab'): la validazione server risponde con la form,
# l'errore e i campi precompilati con 'ab' e 'domani'
curl -i -X POST -d "titolo=ab&scadenza=domani" http://127.0.0.1:5000/nuova
```

[Torna all'esercizio](esercizi.md#esercizio-2)

---

## Soluzione 3

1. **File `app.py`** con `id` progressivi e route `POST /completa/<int:id>`:

```python
# File: app.py
from flask import Flask, abort, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = "chiave-sviluppo-locale"

tasks = [
    {"id": 1, "titolo": "Studiare le form POST", "completato": False},
    {"id": 2, "titolo": "Implementare PRG", "completato": False},
]
prossimo_id = 3


@app.route("/")
def elenco():
    return render_template("elenco.html", tasks=tasks)


@app.route("/nuova", methods=["GET", "POST"])
def nuova():
    global prossimo_id
    if request.method == "POST":
        titolo = request.form.get("titolo", "").strip()
        if len(titolo) >= 3:
            tasks.append({"id": prossimo_id, "titolo": titolo, "completato": False})
            prossimo_id += 1
            flash("Task aggiunto!", "success")
            return redirect(url_for("elenco"))
        return render_template("nuova.html", errore="Titolo non valido (min 3 caratteri).", titolo=titolo)
    return render_template("nuova.html")


# Accetta SOLO POST per modificare lo stato del task
@app.route("/completa/<int:id>", methods=["POST"])
def completa(id):
    for task in tasks:
        if task["id"] == id:
            task["completato"] = True
            flash(f"Task #{id} completato!", "success")
            return redirect(url_for("elenco"))
    abort(404)
```

2. **File `templates/elenco.html`** con il form `POST` per completare ciascun task:

```html
<!-- File: templates/elenco.html -->
<!doctype html>
<html lang="it">
<head><meta charset="utf-8"><title>Todo List</title></head>
<body>
    <h1>Todo List</h1>

    {% with messages = get_flashed_messages(with_categories=true) %}
        {% if messages %}
            <ul>
            {% for categoria, messaggio in messages %}
                <li>[{{ categoria }}] {{ messaggio }}</li>
            {% endfor %}
            </ul>
        {% endif %}
    {% endwith %}

    <p><a href="{{ url_for('nuova') }}">Aggiungi task</a></p>

    <ul>
    {% for task in tasks %}
        <li>
            #{{ task.id }} — {{ task.titolo }}
            {% if task.completato %}
                <strong>(Completato)</strong>
            {% else %}
                {# Form POST dedicata per evitare modifiche di stato via GET #}
                <form action="{{ url_for('completa', id=task.id) }}" method="post" style="display:inline;">
                    <button type="submit">Completa</button>
                </form>
            {% endif %}
        </li>
    {% else %}
        <li>Nessun task</li>
    {% endfor %}
    </ul>
</body>
</html>
```

3. **Verifica su `GET /completa/1`**:

```bash
# Richiedere /completa/1 in GET restituisce 405 Method Not Allowed
curl -i http://127.0.0.1:5000/completa/1

# Richiedere /completa/1 in POST completa il task e restituisce 302 verso /
curl -i -X POST http://127.0.0.1:5000/completa/1
```

[Torna all'esercizio](esercizi.md#esercizio-3)

---

## Soluzione 4

1. **Spiegazione dei 4 bug originali**:
   - **Bug 1 (`secret_key` mancante)**: chiamando `flash(...)`, Flask solleva `RuntimeError: The session is unavailable because no secret key was set.` perché i messaggi flash vengono salvati nella sessione firmata.
   - **Bug 2 (nessuna validazione lato server)**: un invio vuoto crea task con titolo `""`.
   - **Bug 3 (`render_template` dopo `POST`)**: manca il pattern PRG; premendo F5 il browser reinvia la `POST` duplicando il task.
   - **Bug 4 (`name` mancante sull'`<input>`)**: senza `name="titolo"`, il browser non include il campo nel payload `POST`, quindi `request.form.get("titolo", "")` vale sempre `""`.

2. **Codice rifattorizzato completo**:

```python
# File: app.py (versione rifattorizzata completa)
from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__)
# Imposta la secret_key necessaria per flash()
app.secret_key = "chiave-sviluppo-locale"

tasks = [
    {"id": 1, "titolo": "Ripassare GET e POST", "completato": False},
    {"id": 2, "titolo": "Applicare pattern PRG", "completato": True},
]
prossimo_id = 3


@app.route("/")
def elenco():
    # Legge la ricerca dalla query string (form GET)
    q = request.args.get("q", "").strip()
    if q:
        visibili = [t for t in tasks if q.lower() in t["titolo"].lower()]
    else:
        visibili = tasks
    return render_template("elenco.html", tasks=visibili, q=q)


@app.route("/nuova", methods=["GET", "POST"])
def nuova():
    global prossimo_id
    if request.method == "POST":
        titolo = request.form.get("titolo", "").strip()
        # Validazione lato server tra 3 e 60 caratteri
        if not titolo:
            errore = "Il titolo è obbligatorio."
        elif len(titolo) < 3 or len(titolo) > 60:
            errore = "Il titolo deve essere compreso tra 3 e 60 caratteri."
        else:
            tasks.append({"id": prossimo_id, "titolo": titolo, "completato": False})
            prossimo_id += 1
            flash("Task aggiunto con successo!", "success")
            # Applica PRG: redirect verso la route GET 'elenco'
            return redirect(url_for("elenco"))

        # Su errore, ri-renderizza la form mantenendo 'titolo'
        return render_template("nuova.html", errore=errore, titolo=titolo)

    return render_template("nuova.html")
```

```html
<!-- File: templates/base.html -->
<!doctype html>
<html lang="it">
<head>
    <meta charset="utf-8">
    <title>{% block titolo %}Todo List{% endblock %}</title>
</head>
<body>
    <header>
        <h1>Todo List</h1>
        <nav>
            <a href="{{ url_for('elenco') }}">Elenco</a> |
            <a href="{{ url_for('nuova') }}">Nuovo task</a>
        </nav>
    </header>

    <main>
        {# Mostra eventuali messaggi flash generati prima di un redirect #}
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                <ul>
                {% for categoria, messaggio in messages %}
                    <li><strong>[{{ categoria }}]</strong> {{ messaggio }}</li>
                {% endfor %}
                </ul>
            {% endif %}
        {% endwith %}

        {% block contenuto %}{% endblock %}
    </main>
</body>
</html>
```

```html
<!-- File: templates/elenco.html -->
{% extends "base.html" %}

{% block titolo %}{{ super() }} — Elenco{% endblock %}

{% block contenuto %}
    {# Form GET per cercare/filtrare: lascia i parametri visibili nell'URL (?q=...) #}
    <form action="{{ url_for('elenco') }}" method="get">
        <input type="text" name="q" value="{{ q|default('') }}" placeholder="Cerca task...">
        <button type="submit">Cerca</button>
    </form>

    <ul>
    {% for task in tasks %}
        <li>#{{ task.id }} — {{ task.titolo }}</li>
    {% else %}
        <li>Nessun task trovato.</li>
    {% endfor %}
    </ul>
{% endblock %}
```

```html
<!-- File: templates/nuova.html -->
{% extends "base.html" %}

{% block titolo %}{{ super() }} — Nuovo task{% endblock %}

{% block contenuto %}
    <h2>Nuovo task</h2>
    {% if errore %}
        <p><strong>Errore:</strong> {{ errore }}</p>
    {% endif %}

    {# Form POST con attributo name="titolo" e value preservato #}
    <form action="{{ url_for('nuova') }}" method="post">
        <label for="titolo">Titolo:</label>
        <input id="titolo" type="text" name="titolo" value="{{ titolo|default('') }}">
        <button type="submit">Salva</button>
    </form>
{% endblock %}
```

[Torna all'esercizio](esercizi.md#esercizio-4)
