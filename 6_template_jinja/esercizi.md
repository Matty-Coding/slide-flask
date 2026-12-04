# Esercizi: Template con Jinja2

## Esercizio 1
**Aggiungere la navbar in `base.html` con `url_for` e collegare `style.css`**

Prepara la struttura delle cartelle dentro `todolist/`:

```text
todolist/
├── app.py
├── static/
│   └── style.css
└── templates/
    ├── base.html
    ├── index.html
    └── about.html
```

1. In `app.py`, crea due route `/` (`index`) e `/about` (`about`) che usano `render_template("index.html")` e `render_template("about.html")`.
2. Crea `templates/base.html` con:
   - un `<link rel="stylesheet">` che carica `static/style.css` tramite `url_for('static', filename='style.css')`;
   - una `<nav>` con due link verso `index` e `about` generati con `url_for(...)` (senza URL scritti a mano);
   - i due blocchi `{% block titolo %}` e `{% block contenuto %}`.
3. Crea `templates/index.html` e `templates/about.html` che estendono `base.html` (`{% extends "base.html" %}`), usando `{{ super() }}` nel blocco `titolo`.
4. Scrivi un `static/style.css` con layout base (margini del `body`, bordo sotto `<nav>`, niente variabili CSS né framework).

*Indizio 1*: `{% extends "base.html" %}` deve trovarsi sempre alla primissima riga dei file figli.  
*Indizio 2*: per controllare che il CSS sia caricato bene, verifica con `curl -i http://127.0.0.1:5000/static/style.css` che restituisca `200 OK`.

[Vai alla soluzione](soluzioni.md#soluzione-1)

---

## Esercizio 2
**Mostrare `'Nessun task'` se la lista è vuota e numerare i task con `loop.index`**

Estendi `app.py` e `templates/index.html` della Todo List partendo da questa lista di dizionari:

```python
# Dati di partenza da inserire in app.py
TASKS = [
    {"id": 1, "titolo": "Studiare Jinja2", "completato": True},
    {"id": 2, "titolo": "Creare base.html", "completato": False},
    {"id": 3, "titolo": "Provare i filtri", "completato": False},
]
```

1. Nella view `index()`, leggi un parametro opzionale `?vuota=1` dalla query string (`request.args.get("vuota")`): se vale `"1"`, passa al template una lista vuota `[]`, altrimenti passa `TASKS`.
2. In `templates/index.html`:
   - mostra il titolo `"ELENCO TASK"` usando il filtro `|upper` e accanto il numero totale di task con `|length`;
   - usa `{% for task in tasks %} ... {% else %} ... {% endfor %}` per stampare ogni task numerato con `loop.index` (es. `1. Studiare Jinja2`) e il suo stato (`Completato` oppure `Da fare`);
   - nel ramo `{% else %}`, mostra `<p>Nessun task</p>`.
3. Verifica nel browser (o con `curl`) sia `http://127.0.0.1:5000/` sia `http://127.0.0.1:5000/?vuota=1`.

*Indizio*: `{% else %}` dentro `{% for %}` viene eseguito automaticamente solo quando `tasks` è vuota, senza bisogno di aggiungere un `{% if tasks %}` attorno al ciclo.

[Vai alla soluzione](soluzioni.md#soluzione-2)
    
---
    
## Esercizio 3
**Creare una macro riutilizzabile per la card di un task e un filtro personalizzato**

Migliora la Todo List separando il markup di ogni singolo task in una **macro** dedicata e aggiungendo un **filtro personalizzato**:

1. Crea il file `templates/macros.html` con una macro `card_task(task)` che generi un `<article class="card">` contenente:
   - l'ID e il titolo del task (con eventuale descrizione opzionale stampata tramite `{{ task.nota|default('Nessuna nota') }}`);
   - lo stato del task formattato con un filtro personalizzato `etichetta_stato`.
2. In `app.py`, registra il filtro personalizzato `@app.template_filter("etichetta_stato")` che trasforma `True` in `"Completato"` e `False` in `"Da fare"`.
3. Importa `card_task` in `templates/index.html` (`{% from "macros.html" import card_task %}`) e usala dentro il ciclo `{% for task in tasks %}`.
4. Aggiungi in `static/style.css` una semplice regola per `.card` (bordo e spaziatura base).

*Indizio 1*: per usare un filtro personalizzato dentro la macro, non serve importarlo nel template: Flask lo rende disponibile globalmente a Jinja2.  
*Indizio 2*: prova a lasciare un task senza la chiave `"nota"` nel dizionario per verificare l'effetto di `|default('Nessuna nota')`.

[Vai alla soluzione](soluzioni.md#soluzione-3)

---

## Esercizio 4
**Riepilogo con refactoring: spostare la logica dal template, rimuovere `|safe` pericoloso e correggere la sintassi**

Il seguente codice `app.py` + `templates/lista_brutta.html` contiene **quattro errori** comuni visti nel capitolo:

```python
# File di partenza: app.py
from flask import Flask, render_template, request

app = Flask(__name__)

TASKS = [
    {"id": 1, "titolo": "Comprare il pane", "completato": True},
    {"id": 2, "titolo": "<script>alert('XSS')</script>", "completato": False},
    {"id": 3, "titolo": "Ripassare Jinja2", "completato": False},
]


@app.route("/")
def index():
    # Passa tutto grezzo al template, inclusa la ricerca dalla query string
    cerca = request.args.get("cerca", "")
    return render_template("lista_brutta.html", tasks=TASKS, cerca=cerca)
```

```html
<!-- File di partenza: templates/lista_brutta.html -->
{# Problema 1: manca {% extends "base.html" %} e usa HTML duplicato #}
<!doctype html>
<html>
<body>
    {# Problema 2: usa |safe su un parametro che arriva dall'utente! #}
    <h1>Ricerca: {{ cerca|safe }}</h1>

    {# Problema 3: logica di conteggio/filtro fatta dentro il template con {% set %} #}
    {% set da_fare = [] %}
    {% for t in tasks %}
        {% if not t.completato %}
            {% set _ = da_fare.append(t) %}
        {% endif %}
    {% endfor %}

    <p>Task da fare: {{ da_fare|length }}</p>

    <ul>
    {% for task in da_fare %}
        {# Problema 2 bis: |safe su titolo proveniente dai dati! #}
        <li>{{ loop.index }}. {{ task.titolo|safe }}</li>
    {# Problema 4: blocco for aperto e mai chiuso con endfor! #}
    </ul>
</body>
</html>
```

Rifattorizza il progetto correggendo tutti e quattro i problemi:
1. Sposta il filtraggio dei task da fare (e l'eventuale filtro testuale `cerca`) dentro la view Python `index()` in `app.py`.
2. Rimuovi ogni `|safe` per riattivare l'auto-escaping su `cerca` e su `task.titolo` (verifica che `<script>alert('XSS')</script>` venga stampato come semplice testo!).
3. Chiudi correttamente tutti i blocchi Jinja2 (`{% endfor %}`, `{% endif %}`) e gestisci il caso di lista vuota con `{% else %}`.
4. Trasforma il template facendolo estendere `base.html` (con navbar `url_for` e `static/style.css`) e riutilizzando la macro `card_task` per visualizzare i risultati.

*Indizio*: per verificare l'auto-escaping senza dubbi, ispeziona la pagina con `curl http://127.0.0.1:5000/` e controlla che `<script>` sia diventato `&lt;script&gt;`.

[Vai alla soluzione](soluzioni.md#soluzione-4)
