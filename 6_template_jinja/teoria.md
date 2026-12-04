# Template con Jinja2

## Introduzione

Nel capitolo precedente abbiamo toccato con mano un limite evidente: costruire pagine HTML lunghe concatenando stringhe dentro le view Python rende il codice illeggibile, mescola dati e impaginazione ed espone al rischio di XSS. In questo capitolo introduciamo **Jinja2**, il motore di template integrato in Flask. Impareremo a tenere separati il codice Python dai file HTML, a generare liste dinamiche in sicurezza grazie all'auto-escaping, a riutilizzare layout e componenti con l'ereditarietà e le macro, e a servire il nostro primo foglio di stile CSS dalla cartella `static/`.

---

## Richiamo dai capitoli precedenti

- **Capitolo 2**: insieme a Flask viene installato automaticamente **Jinja2** (il motore di template) e **MarkupSafe** (per la sicurezza dell'HTML).
- **Capitolo 3**: passando `__name__` a `Flask(__name__)`, Flask sa in quale cartella del progetto cercare `templates/` e `static/`.
- **Capitolo 4**: `url_for("endpoint")` genera URL dinamici senza scriverli a mano; esiste sempre una regola automatica `static` per `/static/<path:filename>`.

---

## 1. Perché i template: separazione delle responsabilità

Quando un'applicazione web cresce, applichiamo uno dei principi fondamentali dell'ingegneria del software: la **separazione delle responsabilità** (*Separation of Concerns*).

- **Le view Python (`app.py`)** si occupano della **logica**: leggere la richiesta, filtrare o preparare i dati della Todo List, decidere quale pagina mostrare.
- **I template Jinja2 (file `.html` in `templates/`)** si occupano solo della **presentazione**: decidere in quali tag HTML inserire quei dati.

Un **template** è quindi un file HTML che contiene dei segnaposto speciali: al momento della richiesta, Jinja2 sostituisce i segnaposto con i dati veri inviati da Python e produce la pagina HTML finale da spedire al browser.

---

## 2. Cartella `templates/`, `render_template` e passaggio di variabili

Per usare i template in Flask non devi configurare nulla di complicato, ma devi rispettare una convenzione precisa sulla struttura delle cartelle del progetto `todolist`:

- **Principio strutturale adottato**: separiamo per ruolo i file eseguibili Python (nella radice del progetto), i template HTML dinamici (nella cartella `templates/`) e le risorse statiche servite tali e quali come CSS o immagini (nella cartella `static/`). Flask si aspetta proprio questi due nomi di cartella accanto a `app.py` (documentazione ufficiale: [Rendering Templates](https://flask.palletsprojects.com/en/stable/quickstart/#rendering-templates)).

```text
todolist/
├── app.py
├── static/
│   └── style.css
└── templates/
    ├── base.html
    └── index.html
```

### Come si chiama un template: `render_template`
Importiamo `render_template()` da `flask`. Il primo argomento è il percorso del file **relativo alla cartella `templates/`**; gli argomenti nominali successivi (`chiave=valore`) diventano variabili disponibili dentro il template.

| Funzione | Parametri | Valore restituito | Documentazione |
|---|---|---|---|
| `render_template(template_name_or_list, **context)` | Nome del file in `templates/` + coppie `nome=valore` da passare al template | `str`: l'HTML già renderizzato (che Flask trasforma in `Response` `200 OK` `text/html`) | [Flask API — `render_template`](https://flask.palletsprojects.com/en/stable/api/#flask.render_template) |

```python
# File: app.py — passa variabili dalla view al template index.html
from flask import Flask, render_template

app = Flask(__name__)


@app.route("/")
def index():
    # Renderizza templates/index.html passando la variabile 'titolo'
    return render_template("index.html", titolo="Todo List")
```

### Domanda 1
Riflettendo sulla separazione delle cartelle appena vista: perché non mettiamo un file CSS dentro `templates/` e non mettiamo `index.html` nella radice accanto ad `app.py`? Cosa cambia per Flask e per chi lavora sul progetto?

[Vai alla risposta](risposte.md#risposta-1)

---

## 3. Sintassi Jinja2: `{{ }}`, `{% %}`, `{# #}`

Un file `.html` per Jinja2 contiene normale HTML mescolato a **tre soli tipi di delimitatori**:

| Sintassi | Nome | A cosa serve | Esempio |
|---|---|---|---|
| `{{ ... }}` | **Espressione / Stampa** | Valuta un'espressione o variabile e ne stampa il risultato nell'HTML | `<h1>{{ titolo }}</h1>` |
| `{% ... %}` | **Istruzione (Statement)** | Controlla il flusso (`if`, `for`, `extends`, `block`, `macro`, `include`) senza stampare testo diretto | `{% if tasks %} ... {% endif %}` |
| `{# ... #}` | **Commento Jinja** | Nota interna per chi legge il template: **viene rimossa** da Jinja2 e non arriva mai nel sorgente HTML del browser | `{# Questo commento resta solo sul server #}` |

> **Nota**: al contrario di `{# ... #}`, un normale commento HTML (`<!-- commento -->`) *viene invece inviato* al browser ed è visibile con "Visualizza sorgente pagina".

```html
<!-- File: templates/esempio_sintassi.html -->
{# Questo commento Jinja sparisce prima di arrivare al browser #}
<h1>{{ titolo }}</h1>
<p>Numero di caratteri: {{ titolo|length }}</p>
```

```bash
# Verifica dal terminale l'HTML finale generato da Jinja2 (simile a "Visualizza sorgente" del browser)
curl http://127.0.0.1:5000/
```

---

## 4. Condizionali, cicli, `loop.index` e liste vuote (`else` nel `for`)

Nella Todo List vogliamo mostrare dinamicamente un elenco di task e gestire in modo elegante il caso in cui la lista sia vuota.

### Condizionali (`if` / `elif` / `else`)
```html
<!-- File: templates/stato.html -->
{# Controlla il valore booleano della variabile 'completato' #}
{% if task.completato %}
    <span>[Fatto]</span>
{% else %}
    <span>[Da fare]</span>
{% endif %}
```
Ricorda che in Jinja2 **ogni blocco `{% if ... %}` va chiuso esplicitamente con `{% endif %}`** (non esiste l'indentazione significativa come in Python).

### Cicli `for`, `loop.index` ed `else` per le liste vuote
Dentro un blocco `{% for elemento in lista %}`, Jinja2 mette a disposizione automaticamente una variabile speciale chiamata **`loop`**:
- **`loop.index`**: numero dell'iterazione corrente partendo da **`1`** (`1, 2, 3, ...`, comodissimo per numerare i task per l'utente).
- `loop.index0`: numero dell'iterazione partendo da `0`.
- `loop.first` / `loop.last`: booleani `True` al primo o all'ultimo giro.

Inoltre, Jinja2 offre una sintassi comodissima per evitare un `if` esterno quando una lista potrebbe essere vuota: la clausola **`{% else %}` dentro il `{% for %}`**, che viene eseguita **solo se la sequenza è vuota**!


```html
<!-- File: templates/elenco.html -->
{# Elenca i task numerandoli con loop.index; se 'tasks' è vuota esegue il ramo else #}
<ul>
{% for task in tasks %}
    <li>{{ loop.index }}. {{ task.titolo }}</li>
{% else %}
    <li>Nessun task presente nella Todo List.</li>
{% endfor %}
</ul>
```

### Domanda 2
In un template scrivi `{% for t in tasks %}<li>{{ loop.index }} - {{ t.titolo }}</li>{% else %}<p>Vuoto</p>{% endfor %}`. Cosa produce Jinja2 se `tasks = []`? E cosa stampa invece per il primo elemento se `tasks = [{"titolo": "Latte"}]`?

[Vai alla risposta](risposte.md#risposta-2)

---

## 5. *Auto-escaping*: cos'è, perché protegge da XSS e perché evitare `|safe`

Immagina che un utente della Todo List crei un task inserendo come titolo il testo:
`<script>alert('Attacco XSS!');</script>`

Se concatenassimo stringhe Python a mano (come nel Capitolo 5), il browser eseguirebbe quel tag `<script>` come codice JavaScript vero e proprio: questa vulnerabilità si chiama **XSS** (*Cross-Site Scripting*).

In Flask, Jinja2 attiva di default l'**auto-escaping** per tutti i file `.html` (usando la libreria *MarkupSafe*): ogni volta che stampi una variabile con `{{ variabile }}`, Jinja2 converte automaticamente i caratteri speciali HTML in entità innocue:
- `<` diventa `&lt;`
- `>` diventa `&gt;`
- `&` diventa `&amp;`
- `"` diventa `&#34;`
- `'` diventa `&#39`

Risultato: nel browser vedrai letteralmente il *testo* `<script>alert('Attacco XSS!');</script>` sullo schermo, **senza** che venga eseguito alcuno script!

### Quando si usa `|safe` (e perché evitarlo)
Il filtro `|safe` dice a Jinja2: *"Fidati di questa stringa, contiene HTML sicuro, non fare l'escape"*.

**Pericolo**: non usare **mai** `|safe` su dati che arrivano dall'utente (query string, form, database popolato dagli utenti), perché disattiva la protezione anti-XSS e permette a chiunque di iniettare JavaScript malevolo nella tua pagina! Usalo solo in casi rarissimi su HTML generato interamente da codice Python fidato e controllato da te.

![autoescaping jinja2](./assets/autoescaping_jinja2.png)

```python
# File: app.py — esempio dimostrativo su auto-escaping vs |safe
from flask import Flask, render_template_string

app = Flask(__name__)


@app.route("/xss-demo")
def xss_demo():
    # Simuliamo un titolo malevolo inserito da un utente
    titolo_utente = "<script>alert('XSS');</script>"
    # render_template_string usa le stesse regole di auto-escaping dei file .html
    return render_template_string(
        """
        <h2>Con auto-escaping (SICURO, default):</h2>
        <p>{{ testo }}</p>

        <h2>Con |safe (PERICOLOSO su input utente):</h2>
        <p>{{ testo|safe }}</p>
        """,
        testo=titolo_utente,
    )
```

---

## 6. Filtri built-in e filtri personalizzati

In Jinja2 i **filtri** trasformano il valore di una variabile prima che venga stampato. Si applicano con il simbolo pipe `|` (e possono anche essere concatenati in sequenza): `{{ variabile|filtro }}`.

### Filtri built-in più utili
| Filtro | Cosa fa | Esempio | Risultato |
|---|---|---|---|
| `upper` / `lower` | Converte in maiuscolo / minuscolo | `{{ "todo"|upper }}` | `TODO` |
| `capitalize` | Prima lettera maiuscola | `{{ "spesa"|capitalize }}` | `Spesa` |
| `length` | Restituisce il numero di elementi o caratteri | `{{ tasks|length }}` | `3` |
| `default('testo')` | Usa il valore di fallback se la variabile è non definita (o falsa con secondo argomento `true`) | `{{ nota|default('Nessuna nota') }}` | `Nessuna nota` |
| `join(', ')` | Unisce gli elementi di una lista in una stringa | `{{ ["A", "B"]|join(", ") }}` | `A, B` |

```html
<!-- File: templates/filtri_esempio.html -->
{# Stampa il titolo tutto maiuscolo e conta quanti task ci sono nella lista #}
<h1>{{ titolo|upper }} ({{ tasks|length }})</h1>
<p>Autore: {{ autore|default("Anonimo") }}</p>
```

### Filtri personalizzati in Flask
Se ti serve una formattazione specifica per la tua app (ad esempio trasformare un booleano `True`/`False` in `"Completato"`/`"Da fare"`), puoi registrare un filtro Python personale usando il decoratore `@app.template_filter("nome")`:

```python
# File: app.py — registrazione di un filtro personalizzato per Jinja2
from flask import Flask, render_template

app = Flask(__name__)


# Registra la funzione come filtro utilizzabile nei template con {{ valore|etichetta_stato }}
@app.template_filter("etichetta_stato")
def etichetta_stato(completato):
    return "Completato" if completato else "Da fare"
```

Nel template potrai poi scrivere semplicemente: `{{ task.completato|etichetta_stato }}`.

---

## 7. Ereditarietà dei template: `base.html`, `block`, `extends`, `super()`

Immagina di avere 5 pagine nella Todo List (`index.html`, `about.html`, `dettaglio.html`, ...). Senza ereditarietà dovresti copiare e incollare `<!doctype html>`, `<head>`, `<link>` al CSS, intestazione e menu `<nav>` in **tutti e 5 i file**. Se cambi una voce nel menu, devi modificarla 5 volte!

Jinja2 risolve il problema con l'**ereditarietà dei template** (documentazione ufficiale: [Template Inheritance](https://flask.palletsprojects.com/en/stable/patterns/templateinheritance/)):

1. Crei un template genitore **`base.html`** con lo scheletro comune di tutto il sito e definisci dei "segnaposto sovrascrivibili" chiamati **`{% block nome %}...{% endblock %}`**.
2. Ogni pagina figlia inizia **alla primissima riga** con **`{% extends "base.html" %}`** e ridefinisce solo i `block` che vuole riempire o cambiare.
3. Se una pagina figlia vuole **aggiungere** qualcosa a un blocco senza cancellare ciò che c'era già in `base.html`, chiama **`{{ super() }}`** dentro quel blocco.

```html
<!-- File: templates/base.html -->
<!doctype html>
<html lang="it">
<head>
    <meta charset="utf-8">
    {# Blocco titolo con valore di default se la pagina figlia non lo ridefinisce #}
    <title>{% block titolo %}Todo List{% endblock %}</title>
    {% block extra_head %}{% endblock %}
</head>
<body>
    <header>
        <h1>La mia Todo List</h1>
        <nav>
            <a href="{{ url_for('index') }}">Home</a> |
            <a href="{{ url_for('about') }}">About</a>
        </nav>
    </header>

    <main>
        {# Qui ogni pagina figlia inserirà il proprio contenuto specifico #}
        {% block contenuto %}{% endblock %}
    </main>

    <footer>
        <p>Corso Flask — Progetto Todo List</p>
    </footer>
</body>
</html>
```

```html
<!-- File: templates/index.html -->
{# Prima riga obbligatoria: indica che questo template eredita da base.html #}
{% extends "base.html" %}

{# Mantiene "Todo List" dal padre usando super() e aggiunge " - Home" #}
{% block titolo %}{{ super() }} — Home{% endblock %}

{# Riempie il blocco principale 'contenuto' di base.html #}
{% block contenuto %}
    <h2>Funziona tutto</h2>
    <p>Benvenuto nella pagina iniziale della Todo List.</p>
{% endblock %}
```

### Domanda 3
In `index.html`, se scrivi `{% block titolo %}Home — {{ super() }}{% endblock %}` e `base.html` contiene `{% block titolo %}Todo List{% endblock %}`, cosa comparirà dentro il tag `<title>` dell'HTML finale?

[Vai alla risposta](risposte.md#risposta-3)

---

## 8. `include` e `macro` per componenti riutilizzabili

Oltre all'ereditarietà dall'alto verso il basso (`base.html` → `index.html`), esistono due strumenti per riutilizzare pezzi di HTML più piccoli:

1. **`{% include "nome_file.html" %}`**: copia letteralmente un frammento di template in quel punto (es. `{% include "_navbar.html" %}`), condividendo le stesse variabili della pagina. È ideale per sezioni fisse ripetute (header, footer, banner).
2. **`{% macro nome(parametri) %}...{% endmacro %}`**: è l'equivalente di una **funzione Python**, ma per generare pezzi di HTML! Accetta parametri (es. un singolo `task`) e può essere chiamata più volte in un ciclo o in pagine diverse importandola con `{% from "macros.html" import card_task %}`.

```html
<!-- File: templates/macros.html -->
{# Macro riutilizzabile che riceve un dizionario 'task' e disegna una card HTML #}
{% macro card_task(task) %}
<article class="card">
    <h3>#{{ task.id }} — {{ task.titolo }}</h3>
    {% if task.completato %}
        <p class="stato fatto">Completato</p>
    {% else %}
        <p class="stato aperto">Da fare</p>
    {% endif %}
</article>
{% endmacro %}
```

Per usarla dentro `templates/index.html`:

```html
<!-- Uso della macro dentro un ciclo for -->
{% from "macros.html" import card_task %}

{% for task in tasks %}
    {{ card_task(task) }}
{% else %}
    <p>Nessun task presente.</p>
{% endfor %}
```

### Domanda 4
Quando è meglio usare `{% include %}` rispetto a una `{% macro %}`?

[Vai alla risposta](risposte.md#risposta-4)

---

## 9. `url_for` con `static` e cartella `static/`

I file CSS, le immagini e gli script JavaScript non vanno passati da `render_template`: sono **file statici**, cioè vengono serviti esattamente come si trovano su disco.

In Flask questi file vanno messi dentro la cartella **`static/`** (ad esempio `static/style.css`). Per generare il loro URL nel template **non** devi scrivere `href="/static/style.css"` a mano: usi ancora **`url_for`**, passando come endpoint `'static'` e come argomento `filename`:

```html
{{ url_for('static', filename='style.css') }}
```

Questo genera `"/static/style.css"` (gestendo automaticamente eventuali prefissi dell'applicazione in produzione).

---

## 10. Collegare un file CSS di base da `static/`

Colleghiamo ora un foglio di stile minimale in `templates/base.html` (ricordando le regole del corso: solo **layout base** senza variabili CSS né framework esterni).

```css
/* File: static/style.css — solo layout base per leggibilità */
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

.card {
    border: 1px solid #ddd;
    padding: 12px;
    margin-bottom: 10px;
}
```

```html
<!-- Dentro il <head> di templates/base.html -->
<link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
```

---

## 11. Passare strutture dati dalla view e cosa NON mettere nel template

Torniamo ora all'**esempio guida** del capitolo: trasformare l'app da una singola stringa a un elenco reale di task (una lista di dizionari) renderizzato da `index.html` che estende `base.html`.

In Jinja2 puoi accedere ai campi di un dizionario sia con le parentesi `task["titolo"]` sia con il punto `task.titolo` (molto pulito e leggibile).

```python
# File: app.py — passa una lista di dizionari al template index.html
from flask import Flask, render_template

app = Flask(__name__)

# Dati fittizi in memoria della Todo List
TASKS = [
    {"id": 1, "titolo": "Studiare i template Jinja2", "completato": True},
    {"id": 2, "titolo": "Creare base.html e style.css", "completato": False},
    {"id": 3, "titolo": "Costruire la macro per la card", "completato": False},
]


@app.route("/")
def index():
    # Prepariamo in Python eventuali calcoli/conteggi prima di chiamare il template
    totale_completati = sum(1 for t in TASKS if t["completato"])
    return render_template(
        "index.html",
        tasks=TASKS,
        totale_completati=totale_completati,
    )


@app.route("/about")
def about():
    return render_template("about.html")
```

```html
<!-- File: templates/index.html -->
{% extends "base.html" %}
{% from "macros.html" import card_task %}

{% block titolo %}{{ super() }} — Elenco{% endblock %}

{% block contenuto %}
    <h2>I miei task ({{ tasks|length }} totali, {{ totale_completati }} completati)</h2>

    {# Itera sulla lista di dizionari chiamando la macro per ogni task #}
    {% for task in tasks %}
        {{ card_task(task) }}
    {% else %}
        <p>Nessun task presente al momento.</p>
    {% endfor %}
{% endblock %}
```

### Cosa NON mettere mai in un template Jinja2
Anche se Jinja2 permette di fare piccole operazioni, il template **non è il posto per la logica di business**:
- **NO** query al database o lettura/scrittura di file.
- **NO** calcoli complessi, ordinamenti articolati o filtri sui dati pesanti (falli prima nella view Python e passa al template dati già pronti, come abbiamo fatto con `totale_completati`).
- **NO** modifiche allo stato dell'applicazione (i template devono solo *leggere* e *mostrare*, mai modificare dati).

---

## Riepilogo

1. I template separano **logica** (Python/view) e **presentazione** (HTML in `templates/`).
2. **`render_template("file.html", var=valore)`** compila il template passando le variabili di contesto.
3. I tre delimitatori Jinja2 sono **`{{ ... }}`** (stampa), **`{% ... %}`** (controllo/blocchi) e **`{# ... #}`** (commento lato server).
4. Nel `{% for %}` puoi usare **`loop.index`** per numerare e **`{% else %}`** per gestire le liste vuote.
5. L'**auto-escaping** converte automaticamente caratteri come `<` e `>` proteggendo da **XSS**; evitare **`|safe`** su dati non fidati.
6. I **filtri** (`|upper`, `|length`, `|default`) e i filtri personalizzati (`@app.template_filter`) formattano i valori in uscita.
7. L'**ereditarietà** (`base.html`, `{% extends %}`, `{% block %}`, `{{ super() }}`), insieme a **`include`** e **`macro`**, elimina la duplicazione dell'HTML.
8. I file CSS e le immagini stanno in **`static/`** e si collegano con **`url_for('static', filename='...')`**.

### Domanda 5
Vuoi mostrare nella pagina `index.html` solo i task non completati ordinati alfabeticamente per titolo. È meglio fare il filtraggio e l'ordinamento dentro il template Jinja2 con `{% if %}` o dentro la view Python prima di chiamare `render_template(...)`? Perché?

[Vai alla risposta](risposte.md#risposta-5)

---

## Errori comuni

### 1. Mettere logica pesante dentro i template
- **Sintomo**: file `.html` pieni di variabili temporanee `{% set ... %}`, cicli annidati complessi e calcoli difficili da leggere o debuggare.
- **Causato da**: aver spostato dentro Jinja2 responsabilità che spettano a Python (preparazione, filtraggio, aggregazione dei dati).
- **Correzione**: sposta calcoli, filtraggi e preparazione delle strutture dati nella view Python e passa al template valori già pronti da visualizzare.
- **Come riconoscerlo in futuro**: se ti accorgi di scrivere più righe `{% ... %}` di calcolo che tag HTML, fermati e sposta quella logica in Python.

### 2. Disattivare l'escaping con `|safe` senza motivo
- **Sintomo**: un testo inserito da un utente (es. `<script>...</script>` o `<b>test</b>`) modifica la pagina o esegue codice JavaScript nel browser.
- **Causato da**: **Pericolo** — aver scritto `{{ variabile|safe }}` su un dato che non proviene da codice fidato, disattivando l'auto-escaping di Jinja2.
- **Correzione**: rimuovi `|safe` e lascia che Jinja2 esegua l'escaping automatico con `{{ variabile }}`.
- **Come riconoscerlo in futuro**: ogni occorrenza di `|safe` in un template va verificata con estrema attenzione; se la variabile contiene input utente, è un bug di sicurezza (XSS).

### 3. Dimenticare di chiudere i blocchi `{% endif %}` / `{% endfor %}` / `{% endblock %}`
- **Sintomo**: aprendo la pagina Flask compare **`jinja2.exceptions.TemplateSyntaxError: Unexpected end of template. Jinja was looking for the following tags: 'endif' or 'else'...`**.
- **Causato da**: hai aperto un `{% if %}`, `{% for %}` o `{% block %}` ma hai dimenticato il tag di chiusura corrispondente (oppure hai scritto `{% end if %}` con lo spazio invece di `{% endif %}`).
- **Correzione**: controlla il numero di riga indicato nel traceback e aggiungi il tag di chiusura esatto (`{% endif %}`, `{% endfor %}`, `{% endblock %}`).
- **Come riconoscerlo in futuro**: `TemplateSyntaxError` con `"looking for the following tags"` significa quasi sempre un blocco Jinja2 aperto e non chiuso.

---

## Per approfondire

- [Documentazione ufficiale di Flask — Quickstart: Rendering Templates & Static Files](https://flask.palletsprojects.com/en/stable/quickstart/#rendering-templates)
- [Documentazione ufficiale di Flask — Templates (`render_template`, Auto-escaping, Custom Filters)](https://flask.palletsprojects.com/en/stable/templating/)
- [Documentazione ufficiale di Flask — Pattern: Template Inheritance](https://flask.palletsprojects.com/en/stable/patterns/templateinheritance/)
- [Documentazione ufficiale di Jinja2 — Template Designer Documentation](https://jinja.palletsprojects.com/en/stable/templates/)

---

## Cosa fare ora?

- **Esercizi:** [Esercizi](esercizi.md)
- [Form HTML, GET/POST e pattern PRG](../7_form_e_metodi_http/teoria.md)
