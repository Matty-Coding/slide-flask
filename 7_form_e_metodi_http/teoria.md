# Form HTML, GET/POST e pattern PRG

## Introduzione

Nel capitolo precedente abbiamo separato Python e HTML con Jinja2, ma i task della nostra Todo List erano ancora scritti a mano nel codice sorgente. Un'applicazione web diventa davvero utile quando permette all'utente di **inserire e modificare dati** direttamente dal browser. In questo capitolo impariamo a costruire **form HTML** collegate a Flask, a distinguere quando usare `GET` e `POST`, a validare gli input lato server, a evitare il fastidioso bug del doppio invio tramite il pattern **Post/Redirect/Get (PRG)** e a mostrare messaggi di conferma con `flash()`.

---

## Richiamo dai capitoli precedenti

- **Capitolo 1**: `GET` è un metodo **idempotente** pensato per leggere dati; `POST` **non** è idempotente ed è pensato per inviare dati e modificare lo stato sul server.
- **Capitolo 4**: `@app.route("/percorso", methods=["GET", "POST"])` abilita sia `GET` sia `POST`; `redirect(url_for(...))` risponde con `3xx` + `Location` provocando una nuova `GET`.
- **Capitolo 5**: i dati inviati nel body di una form `POST` si leggono in **`request.form`**, mentre quelli nell'URL si leggono in **`request.args`**.
- **Capitolo 6**: usiamo `templates/` e l'auto-escaping di Jinja2 per visualizzare i dati in sicurezza.

---

## 1. L'elemento `<form>`: `action`, `method` e `name` degli input

Un modulo HTML si definisce con il tag `<form>`. Perché Flask possa ricevere correttamente i dati inseriti dall'utente, servono tre attributi fondamentali:

1. **`action`**: l'URL a cui inviare i dati. Lo generiamo sempre con `{{ url_for('nome_funzione') }}` (mai scritto a mano!).
2. **`method`**: il metodo HTTP da usare (`"get"` oppure `"post"`). Se lo ometti, HTML usa `"get"` di default.
3. **`name` su ogni `<input>`**: è il dettaglio più importante lato Flask! Il valore dell'attributo `name` diventa esattamente la **chiave** dentro `request.form` (o `request.args`). Un campo senza `name` viene **ignorato** dal browser e non parte nella richiesta!

| Attributo HTML | Dove si mette | Ruolo nella comunicazione HTTP / Flask | Esempio |
|---|---|---|---|
| `action` | `<form>` | Destinazione a cui il browser invia il modulo | `action="{{ url_for('nuova') }}"` |
| `method` | `<form>` | Metodo HTTP (`get` o `post`) | `method="post"` |
| `name` | `<input>`, `<textarea>`, `<select>` | Nome della chiave ricevuta in `request.form[name]` | `name="titolo"` |

```html
<!-- File: templates/nuova.html — form minimale con due input dotati di name -->
<form action="{{ url_for('nuova') }}" method="post">
    <div>
        <label for="titolo">Titolo del task:</label>
        {# L'attributo name="titolo" sarà la chiave in request.form #}
        <input id="titolo" type="text" name="titolo">
    </div>
    <div>
        <label for="scadenza">Scadenza (opzionale):</label>
        {# L'attributo name="scadenza" sarà la seconda chiave nel payload POST #}
        <input id="scadenza" type="text" name="scadenza" placeholder="es. 2026-12-10">
    </div>
    <button type="submit">Aggiungi task</button>
</form>
```

Quando invii questo modulo, nella scheda **Network → Payload** dei DevTools vedrai viaggiare nel body della richiesta esattamente `titolo=...&scadenza=...`.

---

## 2. `GET` vs `POST`: quando usare l'uno o l'altro

Come capire se una form deve usare `method="get"` o `method="post"`?

- **Usa `method="get"`** quando la form **non modifica nulla sul server** (es. una barra di ricerca o un filtro nella Todo List):
  - I dati vengono accodati **visibilmente nell'URL** come query string (`?titolo=Spesa`).
  - L'utente può salvare quell'URL nei preferiti o condividerlo.
  - È un'operazione **idempotente** (ricaricare la pagina non crea duplicati).
- **Usa `method="post"`** quando la form **crea, modifica o cancella dati** (es. aggiungere un task o segnarlo come completato):
  - I dati viaggiano **nel body della richiesta HTTP**, non nella barra degli indirizzi (quindi l'URL resta pulito e i valori non restano nella cronologia degli indirizzi).
  - Non ha limiti pratici di lunghezza dell'URL.

```html
<!-- Due form identiche con method diverso per osservare la barra degli indirizzi -->

<!-- 1. Con GET: l'URL nel browser diventa /cerca?q=latte (dati in request.args) -->
<form action="{{ url_for('cerca') }}" method="get">
    <input type="text" name="q" value="latte">
    <button type="submit">Cerca (GET)</button>
</form>

<!-- 2. Con POST: l'URL resta /nuova, i dati viaggiano nel body (dati in request.form) -->
<form action="{{ url_for('nuova') }}" method="post">
    <input type="text" name="titolo" value="latte">
    <button type="submit">Crea (POST)</button>
</form>
```

### Domanda 1
Vuoi aggiungere in cima alla Todo List una piccola form con un menu a tendina per filtrare i task per stato (`tutti`, `attivi`, `completati`) e poter copiare l'URL filtrato per inviarlo a un collega. Scegli `method="get"` o `method="post"`? Perché?

[Vai alla risposta](risposte.md#risposta-1)

---

## 3. Leggere `request.form` e gestire la stessa route in `GET` e `POST`

In Flask è molto comune usare **una sola route** per gestire tutto il ciclo di una form:
1. Quando l'utente apre la pagina (`GET`), la route mostra la form HTML vuota.
2. Quando l'utente preme "Aggiungi" (`POST`), il modulo invia i dati allo **stesso indirizzo**: la route controlla `if request.method == "POST":`, legge `request.form.get(...)` ed elabora i dati.

```python
# File: app.py — prima versione della route /nuova con methods=['GET', 'POST']
from flask import Flask, render_template, request

app = Flask(__name__)

# Archivio temporaneo in memoria
tasks = []


@app.route("/nuova", methods=["GET", "POST"])
def nuova():
    if request.method == "POST":
        # Legge i campi inviati nel body usando la chiave definita nell'attributo 'name'
        titolo = request.form.get("titolo", "").strip()
        scadenza = request.form.get("scadenza", "").strip()
        tasks.append({"titolo": titolo, "scadenza": scadenza, "completato": False})
        return f"<p>Task '{titolo}' salvato! (Versione provvisoria)</p>"

    # Se la richiesta è GET, mostra semplicemente il modulo HTML
    return render_template("nuova.html")
```

---

## 4. Validazione manuale lato server (e perché quella lato client non basta)

Potresti pensare: *"Per impedire che qualcuno mandi un task senza titolo, basta scrivere `<input type="text" name="titolo" required minlength="3">` in HTML!"*

Gli attributi HTML5 (`required`, `minlength`, `maxlength`, `type="email"`) sono utilissimi per migliorare l'esperienza dell'utente onesto, **ma non offrono alcuna sicurezza**. Chiunque può aprire gli strumenti sviluppatore del browser ed eliminare `required`, oppure inviare una richiesta diretta dal terminale con `curl` saltando completamente la pagina HTML!

Per questo la **validazione lato server in Python è obbligatoria**: dobbiamo sempre verificare tutti i dati ricevuti da `request.form` prima di salvarli.

```bash
# Anche se l'HTML avesse <input name="titolo" required>, curl invia comunque titolo vuoto!
curl -i -X POST -d "titolo=" http://127.0.0.1:5000/nuova
```

```python
# Validazione manuale lato server dentro la gestione POST
titolo = request.form.get("titolo", "").strip()
scadenza = request.form.get("scadenza", "").strip()

errore = None
if not titolo:
    errore = "Il titolo è obbligatorio."
elif len(titolo) < 3:
    errore = "Il titolo deve contenere almeno 3 caratteri."
```

### Domanda 2
Hai aggiunto `required` e `maxlength="50"` al tag `<input name="titolo">` nel tuo template HTML. Perché devi comunque controllare `if not titolo` e `len(titolo) > 50` dentro la view Python?

[Vai alla risposta](risposte.md#risposta-2)

---

## 5. Il problema del refresh dopo una `POST` e il pattern **Post/Redirect/Get (PRG)**

Osserva cosa succede se, dopo una `POST` andata a buon fine, la tua view risponde direttamente con `return render_template("elenco.html", tasks=tasks)`:

1. L'utente compila il form e preme **Invia** → il browser esegue `POST /nuova` e riceve `200 OK` con la pagina di elenco.
2. L'utente preme **Ricarica (F5)** nel browser per vedere eventuali novità.
3. Cosa fa il browser quando ricarichi una pagina il cui risultato arriva da una `POST`? **Ripete l'ultima richiesta: invia di nuovo la `POST /nuova` con gli stessi identici dati!** (Mostrando un avviso "Conferma reinvio modulo", e se l'utente accetta crea un **task duplicato**!).

```python
# VERSIONE SBAGLIATA: rispondere con render_template direttamente dopo una POST di successo
@app.route("/nuova-sbagliata", methods=["GET", "POST"])
def nuova_sbagliata():
    if request.method == "POST":
        titolo = request.form.get("titolo", "").strip()
        if titolo:
            tasks.append({"titolo": titolo, "completato": False})
            # SBAGLIATO: se l'utente preme F5, il browser reinvierà questa POST duplicando il task!
            return render_template("elenco.html", tasks=tasks)
    return render_template("nuova.html")
```

### La soluzione standard: Post/Redirect/Get (PRG)
Per eliminare alla radice il doppio invio si usa il pattern **Post/Redirect/Get (PRG)**:
1. **POST**: l'utente invia il form a `/nuova`. Flask valida e salva il task.
2. **Redirect**: invece di restituire HTML (`200`), Flask risponde con `return redirect(url_for("elenco"))` (status `302` o `303`).
3. **GET**: il browser riceve il redirect e fa automaticamente una **nuova richiesta `GET /`** per mostrare l'elenco aggiornato.

Adesso l'ultima richiesta nella cronologia del browser è una innocua `GET /`: se l'utente preme **F5**, ricarica semplicemente l'elenco senza duplicare alcun task!

> **TODO: spiega il flusso di** Post/Redirect/Get — `POST` → `302` → `GET` della pagina finale

```python
# VERSIONE CORRETTA (PRG): dopo una POST valida, esegue sempre un redirect verso una GET
@app.route("/nuova", methods=["GET", "POST"])
def nuova():
    if request.method == "POST":
        titolo = request.form.get("titolo", "").strip()
        if titolo:
            tasks.append({"titolo": titolo, "completato": False})
            # Pattern PRG: redireziona verso la pagina elenco (che risponde in GET)
            return redirect(url_for("elenco"))
    return render_template("nuova.html")
```

### Domanda 3
Dopo l'inserimento di un nuovo task con il pattern PRG, l'utente si ritrova sulla pagina `elenco` e preme F5 (refresh). Quale richiesta invia il browser al server e quanti nuovi task vengono aggiunti alla lista?

[Vai alla risposta](risposte.md#risposta-3)

---

## 6. `flash()` e `get_flashed_messages()` per feedback all'utente

Applicando il pattern PRG nasce però una domanda pratica: se dopo il salvataggio facciamo un `redirect(url_for("elenco"))`, la risposta della `POST` sparisce subito per lasciare posto alla nuova richiesta `GET /`. Come facciamo a mostrare all'utente un messaggio di conferma tipo *"Task aggiunto con successo!"* nella pagina successiva?

Flask risolve questo problema con il sistema di **Message Flashing** ([documentazione ufficiale](https://flask.palletsprojects.com/en/stable/patterns/flashing/)):
- **`flash("messaggio", "categoria")`**: salva temporaneamente un messaggio per la **prossima** richiesta dell'utente (usa internamente la sessione firmata di Flask, motivo per cui richiede di impostare `app.secret_key` — vedremo le sessioni in dettaglio nel Capitolo 8).
- **`get_flashed_messages(with_categories=True)`**: funzione disponibile automaticamente in tutti i template Jinja2; legge i messaggi in attesa e **li cancella subito dopo averli mostrati** (così al refresh successivo non restano bloccati sullo schermo!).

| Funzione | Dove si usa | Parametri | Effetto | Documentazione |
|---|---|---|---|---|
| `flash(message, category='message')` | Nella view Python (prima del `redirect`) | Testo del messaggio e categoria opzionale (`"success"`, `"error"`) | Salva il messaggio fino alla prossima lettura | [Flask API — `flash`](https://flask.palletsprojects.com/en/stable/api/#flask.flash) |
| `get_flashed_messages(with_categories=False)` | Nei template Jinja2 (es. `base.html`) | `with_categories=True` per avere `(categoria, testo)` | Restituisce i messaggi e li rimuove dalla sessione | [Flask — Message Flashing](https://flask.palletsprojects.com/en/stable/patterns/flashing/) |

```python
# In app.py (prima di redirect)
from flask import Flask, flash, redirect, url_for

app = Flask(__name__)
# Obbligatoria per usare flash() (approfondiremo secret_key e sessioni nel Capitolo 8)
app.secret_key = "chiave-sviluppo-locale"
```

```python
# Dentro la view, dopo aver salvato il task:
flash("Task aggiunto", "success")
return redirect(url_for("elenco"))
```

```html
<!-- In templates/base.html (dentro <main>, prima di {% block contenuto %}) -->
{# Legge eventuali messaggi flash in attesa e li mostra una sola volta #}
{% with messages = get_flashed_messages(with_categories=true) %}
    {% if messages %}
        <ul class="flash-list">
        {% for categoria, messaggio in messages %}
            <li class="flash {{ categoria }}">{{ messaggio }}</li>
        {% endfor %}
        </ul>
    {% endif %}
{% endwith %}
```

---

## 7. Introduzione concettuale a CSRF (*Cross-Site Request Forgery*)

[Dimostrazione attacco e difesa contro CSRF](./csrf.md)

---

## 8. Mantenere i valori inseriti in caso di errore

**Il problema**: invia il form con un titolo troppo corto. Compare l'errore, ma i campi sono **vuoti** e l'utente deve riscrivere tutto.

**Domanda**: cosa prova l'utente davanti a un form che si svuota?

**La soluzione**: in caso di errore non facciamo `redirect`: ri-renderizziamo il template passando di nuovo i dati ricevuti.

```python
if len(titolo) < 3:
    errore = "Il titolo deve avere almeno 3 caratteri"
    return render_template("nuova.html", errore=errore, titolo=titolo, scadenza=scadenza)
...
# GET: form vuota, ma le variabili esistono comunque
return render_template("nuova.html", errore=None, titolo="", scadenza="")
```

```html
<input id="titolo" type="text" name="titolo" value="{{ titolo }}">
```

Un solo template per due situazioni: non serve un `{% if %}` attorno al `value`.

**Pericolo**: non passare `None` (stampa `None` nel campo) e non usare `|safe`.

> Quando ci saranno `select` e `checkbox`, ripopolare a mano richiederà `{% if %}` per ogni opzione (`selected`, `checked`): è il motivo per cui nel capitolo 11 useremo Flask-WTF.

### Domanda 4
Perché quando la validazione della form **riesce** facciamo `return redirect(url_for("elenco"))`, mentre quando la validazione **fallisce** facciamo `return render_template("nuova.html", errore=..., titolo=titolo)`?

[Vai alla risposta](risposte.md#risposta-4)

---

## Riepilogo

1. Un `<form>` usa `action="{{ url_for(...) }}"`, `method="get"` o `"post"`, e ogni campo deve avere l'attributo **`name`** per comparire in `request.args` o `request.form`.
2. Usiamo **`GET`** per ricerche/filtri (visibili nell'URL e idempotenti) e **`POST`** per azioni che creano o modificano dati.
3. La validazione lato client (HTML `required`) è comoda ma aggirabile con `curl`: la **validazione lato server in Python** è sempre indispensabile.
4. Il pattern **Post/Redirect/Get (PRG)** evita il doppio invio al refresh rispondendo alla `POST` valida con `redirect(url_for(...))`.
5. **`flash()`** + **`get_flashed_messages()`** mostrano notifiche temporanee dopo un redirect (richiedono `app.secret_key`).
6. Se la validazione fallisce, si ri-renderizza la form mantenendo i valori tramite `value="{{ ... }}"`.
7. Gli attacchi **CSRF** sfruttano i cookie automatici inviando form `POST` da siti esterni (difesa con CSRF token, Cap. 11).
8. Una lista `tasks = []` in memoria si svuota a ogni riavvio del server.

### Domanda 5
Nella Todo List vogliamo aggiungere un pulsante "Completa" accanto a ogni task per segnarlo come completato. Perché è meglio usare una piccola `<form method="post">` invece di un semplice link `<a href="...">` (che fa una `GET`)?

[Vai alla risposta](risposte.md#risposta-5)

---

## Errori comuni

### 1. Rispondere con `render_template` dopo una `POST` di successo
- **Sintomo**: inserisci un task, poi premi F5 per aggiornare la pagina e il browser chiede "Conferma reinvio modulo", creando una copia identica del task.
- **Causato da**: aver restituito `render_template(...)` direttamente nel ramo `POST` invece di applicare il pattern **PRG**.
- **Correzione**: dopo aver salvato i dati in `POST`, chiama `flash(...)` se serve e termina sempre con `return redirect(url_for(...))`.
- **Come riconoscerlo in futuro**: se dopo aver inviato una form l'URL nella barra rimane quello della `POST` e il browser mostra l'avviso di reinvio al refresh, manca il `redirect`.

### 2. Fidarsi dei dati ricevuti (validazione solo lato client)
- **Sintomo**: hai messo `required` o `minlength="3"` nell'HTML, ma nel server arrivano comunque titoli vuoti o troppo corti (o valori negativi).
- **Causato da**: **Pericolo** — i controlli HTML del browser si possono modificare dai DevTools o saltare del tutto inviando richieste dirette con `curl` o script Python.
- **Correzione**: ripeti sempre tutte le regole di validazione dentro la view Python (`if not titolo:`, controlli di lunghezza/tipo) prima di usare i dati.
- **Come riconoscerlo in futuro**: ogni volta che accedi a `request.form`, chiediti cosa succede se un utente invia il campo vuoto o con testo arbitrario via `curl`.

### 3. Dimenticare l'attributo `name` negli `<input>`
- **Sintomo**: invii il form, non ci sono errori di sintassi, ma `request.form` è vuoto (`ImmutableMultiDict([])`) e `request.form.get("titolo")` vale sempre `None`.
- **Causato da**: nell'HTML hai messo `id="titolo"` o `placeholder="Titolo"`, dimenticando **`name="titolo"`**. Il browser invia solo i campi che possiedono l'attributo `name`.
- **Correzione**: verifica che ogni `<input>`, `<select>` e `<textarea>` della form abbia il proprio attributo `name` esatto.
- **Come riconoscerlo in futuro**: se `print(request.form)` stampa un dizionario vuoto dopo un invio `POST`, controlla immediatamente gli attributi `name` nel template HTML.

---

## Per approfondire

- [Documentazione ufficiale di Flask — Quickstart: Accessing Request Data & Redirects](https://flask.palletsprojects.com/en/stable/quickstart/#the-request-object)
- [Documentazione ufficiale di Flask — Pattern: Message Flashing](https://flask.palletsprojects.com/en/stable/patterns/flashing/)
- [Documentazione ufficiale di Flask — API: `flash`, `get_flashed_messages`, `redirect`](https://flask.palletsprojects.com/en/stable/api/)
- [MDN Web Docs — HTML `<form>` element & Sending form data](https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Forms/Sending_and_retrieving_form_data)

---

## Cosa fare ora?

- **Esercizi:** [Esercizi](esercizi.md)
- [Cookie, sessioni e stato](../8_sessioni_e_cookie/teoria.md)
