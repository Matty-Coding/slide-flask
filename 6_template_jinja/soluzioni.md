# Soluzioni degli esercizi

## Soluzione 1

1. **File `app.py`**:

```python
# File: app.py
from flask import Flask, render_template

app = Flask(__name__)


# Pagina principale: renderizza templates/index.html
@app.route("/")
def index():
    return render_template("index.html")


# Pagina informativa: renderizza templates/about.html
@app.route("/about")
def about():
    return render_template("about.html")
```

2. **File `templates/base.html`**:

```html
<!-- File: templates/base.html -->
<!doctype html>
<html lang="it">
<head>
    <meta charset="utf-8">
    {# Blocco titolo predefinito, estendibile dai template figli con super() #}
    <title>{% block titolo %}Todo List{% endblock %}</title>
    {# Collega il foglio di stile in static/style.css usando url_for('static', ...) #}
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
    <header>
        <h1>Todo List</h1>
        {# Barra di navigazione con URL generati dinamicamente dagli endpoint #}
        <nav>
            <a href="{{ url_for('index') }}">Home</a> |
            <a href="{{ url_for('about') }}">About</a>
        </nav>
    </header>

    <main>
        {# Blocco principale che ogni pagina figlia riempirà #}
        {% block contenuto %}{% endblock %}
    </main>
</body>
</html>
```

3. **File `templates/index.html` e `templates/about.html`**:

```html
<!-- File: templates/index.html -->
{# Prima riga: estende base.html #}
{% extends "base.html" %}

{% block titolo %}{{ super() }} — Home{% endblock %}

{% block contenuto %}
    <h2>Funziona tutto</h2>
    <p>Benvenuto nella pagina principale della Todo List.</p>
{% endblock %}
```

```html
<!-- File: templates/about.html -->
{% extends "base.html" %}

{% block titolo %}{{ super() }} — About{% endblock %}

{% block contenuto %}
    <h2>Informazioni</h2>
    <p>Progetto Todo List sviluppato durante il corso Flask.</p>
{% endblock %}
```

4. **File `static/style.css`** (solo layout base):

```css
/* File: static/style.css — layout base senza variabili CSS né framework */
body {
    font-family: sans-serif;
    max-width: 720px;
    margin: 24px auto;
    padding: 0 16px;
}

nav {
    margin-bottom: 16px;
    padding-bottom: 8px;
    border-bottom: 1px solid #ccc;
}
```

[Torna all'esercizio](esercizi.md#esercizio-1)

---

## Soluzione 2

1. **File `app.py`**:

```python
# File: app.py
from flask import Flask, render_template, request

app = Flask(__name__)

TASKS = [
    {"id": 1, "titolo": "Studiare Jinja2", "completato": True},
    {"id": 2, "titolo": "Creare base.html", "completato": False},
    {"id": 3, "titolo": "Provare i filtri", "completato": False},
]


@app.route("/")
def index():
    # Se nella query string c'è ?vuota=1 passiamo una lista vuota per testare {% else %}
    if request.args.get("vuota") == "1":
        lista_corrente = []
    else:
        lista_corrente = TASKS

    return render_template("index.html", titolo="elenco task", tasks=lista_corrente)


@app.route("/about")
def about():
    return render_template("about.html")
```

2. **File `templates/index.html`**:

```html
<!-- File: templates/index.html -->
{% extends "base.html" %}

{% block titolo %}{{ super() }} — Elenco{% endblock %}

{% block contenuto %}
    {# Usa i filtri upper e length sul titolo e sulla lista dei task #}
    <h2>{{ titolo|upper }} ({{ tasks|length }})</h2>

    <ul>
    {# Itera sui task numerandoli con loop.index; se la lista è vuota esegue {% else %} #}
    {% for task in tasks %}
        <li>
            {{ loop.index }}. {{ task.titolo }} —
            {% if task.completato %}Completato{% else %}Da fare{% endif %}
        </li>
    {% else %}
        <li>Nessun task</li>
    {% endfor %}
    </ul>
{% endblock %}
```

Verifica dal terminale:

```bash
# Mostra i 3 task numerati 1, 2, 3
curl http://127.0.0.1:5000/

# Mostra il ramo {% else %}: "Nessun task" e conteggio (0)
curl "http://127.0.0.1:5000/?vuota=1"
```

[Torna all'esercizio](esercizi.md#esercizio-2)

---

## Soluzione 3

1. **File `app.py`** con il filtro personalizzato `etichetta_stato`:

```python
# File: app.py
from flask import Flask, render_template

app = Flask(__name__)

TASKS = [
    {"id": 1, "titolo": "Studiare le macro", "completato": True, "nota": "Cap. 6"},
    {"id": 2, "titolo": "Scrivere filtro custom", "completato": False},
    {"id": 3, "titolo": "Applicare CSS base", "completato": False, "nota": "Solo layout"},
]


# Registra il filtro Jinja2 personalizzato per convertire True/False in etichetta leggibile
@app.template_filter("etichetta_stato")
def etichetta_stato(completato):
    return "Completato" if completato else "Da fare"


@app.route("/")
def index():
    return render_template("index.html", tasks=TASKS)


@app.route("/about")
def about():
    return render_template("about.html")
```

2. **File `templates/macros.html`**:

```html
<!-- File: templates/macros.html -->
{# Macro che genera la card HTML di un singolo task #}
{% macro card_task(task) %}
<article class="card">
    <h3>#{{ task.id }} — {{ task.titolo }}</h3>
    {# Usa il filtro built-in default per le note mancanti #}
    <p>Nota: {{ task.nota|default("Nessuna nota") }}</p>
    {# Usa il filtro personalizzato registrato in app.py #}
    <p>Stato: <strong>{{ task.completato|etichetta_stato }}</strong></p>
</article>
{% endmacro %}
```

3. **File `templates/index.html`**:

```html
<!-- File: templates/index.html -->
{% extends "base.html" %}
{# Importa la macro card_task da templates/macros.html #}
{% from "macros.html" import card_task %}

{% block titolo %}{{ super() }} — Card{% endblock %}

{% block contenuto %}
    <h2>I miei task ({{ tasks|length }})</h2>

    {% for task in tasks %}
        {{ card_task(task) }}
    {% else %}
        <p>Nessun task</p>
    {% endfor %}
{% endblock %}
```

4. **Aggiunta in `static/style.css`**:

```css
/* Stile base per le card dei task */
.card {
    border: 1px solid #ccc;
    padding: 12px;
    margin-bottom: 12px;
}
```

[Torna all'esercizio](esercizi.md#esercizio-3)

---

## Soluzione 4

1. **File `app.py` rifattorizzato** (tutta la logica di filtraggio sta in Python):

```python
# File: app.py (versione rifattorizzata)
from flask import Flask, render_template, request

app = Flask(__name__)

TASKS = [
    {"id": 1, "titolo": "Comprare il pane", "completato": True},
    {"id": 2, "titolo": "<script>alert('XSS')</script>", "completato": False},
    {"id": 3, "titolo": "Ripassare Jinja2", "completato": False},
]


@app.template_filter("etichetta_stato")
def etichetta_stato(completato):
    return "Completato" if completato else "Da fare"


@app.route("/")
def index():
    # Legge la ricerca opzionale dalla query string
    cerca = request.args.get("cerca", "").strip()

    # Filtra in Python solo i task da fare (e applica l'eventuale testo cercato)
    da_fare = [
        t for t in TASKS
        if not t["completato"] and cerca.lower() in t["titolo"].lower()
    ]

    # Passa al template solo i dati già pronti per la presentazione
    return render_template("index.html", tasks=da_fare, cerca=cerca)


@app.route("/about")
def about():
    return render_template("about.html")
```

2. **File `templates/index.html` rifattorizzato** (estende `base.html`, senza `|safe`, con blocchi chiusi e macro):

```html
<!-- File: templates/index.html -->
{% extends "base.html" %}
{% from "macros.html" import card_task %}

{% block titolo %}{{ super() }} — Task da fare{% endblock %}

{% block contenuto %}
    {# Se 'cerca' è valorizzato lo mostra in sicurezza grazie all'auto-escaping #}
    {% if cerca %}
        <h2>Ricerca: {{ cerca }}</h2>
    {% else %}
        <h2>Task da fare</h2>
    {% endif %}

    <p>Trovati {{ tasks|length }} task da fare.</p>

    {# Itera sui task già filtrati da Python; se vuoto mostra il ramo else #}
    {% for task in tasks %}
        {# Niente |safe: il titolo <script>...</script> viene mostrato come testo innocuo #}
        {{ card_task(task) }}
    {% else %}
        <p>Nessun task da fare trovato.</p>
    {% endfor %}
{% endblock %}
```

Verifica dell'auto-escaping dal terminale:

```bash
# Nell'HTML stampato da curl vedrai &lt;script&gt;alert(&#39;XSS&#39;)&lt;/script&gt; al posto di <script>
curl "http://127.0.0.1:5000/?cerca=script"
```

[Torna all'esercizio](esercizi.md#esercizio-4)
