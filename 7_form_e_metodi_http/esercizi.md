# Esercizi: Form HTML, GET/POST e pattern PRG

## Esercizio 1
**Simulare il doppio invio con refresh e poi applicare il pattern PRG**

Parti da questa versione volutamente imperfetta della Todo List:

```python
# File di partenza: app.py
from flask import Flask, render_template, request

app = Flask(__name__)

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
            # BUG DIDATTICO: risponde direttamente con render_template dopo una POST!
            return render_template("elenco.html", tasks=tasks)
    return render_template("nuova.html")
```

```html
<!-- File di partenza: templates/elenco.html -->
<!doctype html>
<html lang="it">
<head><meta charset="utf-8"><title>Todo List</title></head>
<body>
    <h1>Todo List</h1>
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

```html
<!-- File di partenza: templates/nuova.html -->
<!doctype html>
<html lang="it">
<head><meta charset="utf-8"><title>Nuovo task</title></head>
<body>
    <h1>Nuovo task</h1>
    <form action="{{ url_for('nuova') }}" method="post">
        <input type="text" name="titolo">
        <button type="submit">Salva</button>
    </form>
</body>
</html>
```

1. Avvia l'app, apri `http://127.0.0.1:5000/nuova` nel browser, inserisci `"Comprare il latte"` e premi **Salva**.
2. Quando vedi l'elenco, premi **Ricarica (F5)** nel browser: osserva l'avviso "Conferma reinvio modulo" e nota che confermando viene creato un **secondo task identico** (controlla anche i log `POST /nuova` nel terminale!).
3. **Correggi** il codice applicando il pattern **Post/Redirect/Get (PRG)** e aggiungendo `app.secret_key` + `flash("Task aggiunto!", "success")` (mostrato in `elenco.html` con `get_flashed_messages()`).
4. Ripeti l'inserimento e premi F5: verifica nei log che ora il refresh esegue solo `GET /` senza duplicare il task e che il messaggio flash compare una sola volta.

*Indizio 1*: per usare `flash()`, ricordati di impostare `app.secret_key = "chiave-sviluppo-locale"`.  
*Indizio 2*: con PRG il ramo `POST` valido termina con `return redirect(url_for("elenco"))`.

[Vai alla soluzione](soluzioni.md#soluzione-1)

---

## Esercizio 2
**Aggiungere un limite di lunghezza, mostrare l'errore e mantenere i valori inseriti**

Estendi la form `/nuova` della Todo List aggiungendo un campo opzionale **`scadenza`** e regole di validazione lato server:

1. In `templates/nuova.html`, aggiungi un secondo input `<input type="text" name="scadenza">` e assicurati che entrambi i campi (`titolo` e `scadenza`) mantengano il valore scritto dall'utente in caso di errore (`value="{{ ...|default('') }}"`).
2. Nella view `nuova()` in `app.py`, valida i dati lato server:
   - `titolo` è obbligatorio;
   - `titolo` deve avere almeno **3 caratteri** e al massimo **50 caratteri**;
   - se presente, `scadenza` non deve superare **20 caratteri**.
3. Se una regola fallisce, ri-renderizza `nuova.html` mostrando il messaggio d'errore preciso e mantenendo entrambi i valori nei campi.
4. Testa sia dal browser sia aggirando qualsiasi controllo HTML con `curl -i -X POST -d "titolo=ab&scadenza=domani" http://127.0.0.1:5000/nuova`.

*Indizio*: usa `elif len(titolo) < 3 or len(titolo) > 50:` (o due `elif` separati per dare un messaggio ancora più chiaro all'utente).

[Vai alla soluzione](soluzioni.md#soluzione-2)

---

## Esercizio 3
**Aggiungere il bottone "Completa" (`POST`) su ogni task**

Completa l'esempio guida del capitolo aggiungendo la possibilità di segnare un task come completato:

1. In `app.py`, assegna un `id` numerico univoco a ogni task salvato nella lista in memoria `tasks`.
2. Crea una nuova route `@app.route("/completa/<int:id>", methods=["POST"])` che cerchi il task con quell'`id`:
   - se lo trova, imposta `task["completato"] = True`, invia `flash(f"Task #{id} completato!", "success")` e fa `redirect(url_for("elenco"))` (pattern PRG);
   - se l'`id` non esiste, chiama `abort(404)`.
3. In `templates/elenco.html`, per ogni task non ancora completato aggiungi un piccolo `<form action="{{ url_for('completa', id=task.id) }}" method="post">` con un `<button type="submit">Completa</button>`.
4. Verifica anche cosa succede se qualcuno prova a visitare `/completa/1` con `GET` dal browser o con `curl -i http://127.0.0.1:5000/completa/1`.

*Indizio*: una route con `methods=["POST"]` risponderà automaticamente `405 Method Not Allowed` a eventuali richieste `GET`.

[Vai alla soluzione](soluzioni.md#soluzione-3)

---

## Esercizio 4
**Riepilogo con refactoring: riparare una form della Todo List con quattro bug**

Il codice seguente contiene **quattro bug tipici** sulle form HTML e su `GET`/`POST`:

```python
# File di partenza con bug: app.py
from flask import Flask, flash, render_template, request

app = Flask(__name__)
# Bug 1: manca secret_key per usare flash()!

tasks = []


@app.route("/")
def elenco():
    return render_template("elenco.html", tasks=tasks)


@app.route("/nuova", methods=["GET", "POST"])
def nuova():
    if request.method == "POST":
        titolo = request.form.get("titolo", "").strip()
        # Bug 2: nessuna validazione! Accetta anche titoli vuoti
        tasks.append({"id": len(tasks) + 1, "titolo": titolo, "completato": False})
        flash("Task aggiunto!")
        # Bug 3: risponde con render_template invece di redirect (manca PRG)
        return render_template("elenco.html", tasks=tasks)
    return render_template("nuova.html")
```

```html
<!-- File di partenza con bug: templates/nuova.html -->
<form action="{{ url_for('nuova') }}" method="post">
    <!-- Bug 4: manca l'attributo name="titolo" sull'input! -->
    <input id="titolo" type="text" placeholder="Scrivi il task">
    <button type="submit">Invia</button>
</form>
```

1. Individua e spiega brevemente perché ciascuno dei 4 bug rompe l'app (incluso cosa succede chiamando `flash()` senza `secret_key` e perché `request.form.get("titolo")` restituisce `""` senza `name`).
2. Rifattorizza completamente `app.py`, `templates/base.html`, `templates/elenco.html` e `templates/nuova.html` introducendo:
   - `base.html` con la visualizzazione dei messaggi `get_flashed_messages(with_categories=true)`;
   - validazione lato server (titolo tra 3 e 60 caratteri) con mantenimento dei campi su errore;
   - pattern PRG con `redirect(url_for("elenco"))`;
   - barra di ricerca `GET` in `elenco.html` (`?q=...`) che filtra i task senza modificare lo stato del server (così gli studenti confrontano nella stessa app una form `GET` e una form `POST`).

*Indizio*: per la barra di ricerca `GET`, `action="{{ url_for('elenco') }}"` e `method="get"`, e nella view `elenco()` leggi `q = request.args.get("q", "").strip()`.

[Vai alla soluzione](soluzioni.md#soluzione-4)
