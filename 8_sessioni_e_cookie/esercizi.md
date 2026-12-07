# Esercizi: Cookie, sessioni e stato

## Esercizio 1
**Ispezionare il cookie `session` in DevTools (o `curl`) e decodificarne il contenuto**

Crea una piccola app Flask con queste due route:

```python
# File di partenza: app.py
from flask import Flask, session

app = Flask(__name__)
app.secret_key = "chiave-esercizio-otto"


@app.route("/visita")
def visita():
    # Incrementa il contatore visite nella sessione e salva il tema
    visite = session.get("visite", 0) + 1
    session["visite"] = visite
    session["tema"] = "scuro"
    return f"<h1>Visita numero {visite}</h1>"
```

1. Avvia il server e visita `http://127.0.0.1:5000/visita` due o tre volte dal browser (oppure usa `curl -i -c cookies.txt -b cookies.txt http://127.0.0.1:5000/visita`).
2. Apri **DevTools → Application (o Storage) → Cookies → `http://127.0.0.1:5000`** (oppure leggi la riga `session` in `cookies.txt`). Osserva il valore del cookie `session` (diviso in parti da `.`) e i flag `HttpOnly` e `SameSite`.
3. Copia il valore del cookie `session` in uno script `decodifica_cookie.py` e decodifica la prima parte in **Base64** (gestendo il padding `=` ed eventuale prefisso `.` di compressione `zlib`) per verificare che il dizionario `{"tema": "scuro", "visite": ...}` sia leggibile in chiaro!

*Indizio*: se il cookie inizia con `.`, usa `zlib.decompress(...)` dopo `base64.urlsafe_b64decode(...)`; altrimenti la decodifica Base64 restituisce direttamente la stringa JSON.

[Vai alla soluzione](soluzioni.md#soluzione-1)

---

## Esercizio 2
**Cambiare `SECRET_KEY` e osservare cosa accade alla sessione**

Parti dallo stesso file `app.py` dell'Esercizio 1 (con l'aggiunta di una route `/stato` che stampa `session.get("tema", "chiaro")` e `session.get("visite", 0)`):

1. Avvia il server con `app.secret_key = "prima-chiave"`.
2. Visita `/visita` due volte (`visite` arriva a `2`, `tema` è `"scuro"`).
3. Senza chiudere il browser (o conservando `cookies.txt`), modifica nel codice `app.secret_key = "seconda-chiave"` e lascia che il reloader riavvii il server.
4. Ricarica `/stato` (non `/visita`!) e osserva cosa stampa la pagina.
5. Spiega in 3-4 righe cosa è successo tra la firma del vecchio cookie e la nuova `SECRET_KEY`, e perché Flask non ha generato un errore `500`.

*Indizio*: guarda anche nei DevTools cosa accade al cookie `session` dopo che Flask lo rifiuta.

[Vai alla soluzione](soluzioni.md#soluzione-2)

---

## Esercizio 3
**Preferenze della Todo List in sessione: tema, filtro "nascondi completati" e `/reset`**

Estendi la tua app della **Todo List** usando le sessioni persistenti:

1. In `app.py`, imposta `SECRET_KEY` leggendola da `os.environ.get("SECRET_KEY", "dev-todolist")` e configura `PERMANENT_SESSION_LIFETIME = timedelta(days=7)` e `SESSION_COOKIE_SAMESITE = "Lax"`.
2. Crea una route `POST /preferenze` che imposti `session.permanent = True` e salvi in sessione:
   - `tema`: `"chiaro"` o `"scuro"` (validando che sia uno dei due);
   - `nascondi_completati`: booleano `True`/`False`.
3. Nella route `/` (`index`), leggi `session.get("nascondi_completati", False)` e filtra `TASKS` in Python prima di chiamare `render_template("index.html", ...)`.
4. In `templates/base.html`, leggi **direttamente** `session.get('tema', 'chiaro')` per applicare `class="tema-chiaro"` oppure `class="tema-scuro"` al `<body>`, collegato a `static/style.css` (solo layout e colori base, niente variabili CSS).
5. Aggiungi una route `POST /reset` con `session.clear()` e un bottone "Ripristina predefiniti" nella pagina.

*Indizio*: dopo `POST /preferenze` e `POST /reset`, ricorda di applicare il pattern PRG (`return redirect(url_for("index"))`).

[Vai alla soluzione](soluzioni.md#soluzione-3)

---

## Esercizio 4
**Riepilogo con refactoring: correggere un uso sbagliato e insicuro della `session`**

Il seguente file `app_insicura.py` contiene **quattro errori** comuni sull'uso di `session` e cookie:

```python
# File di partenza con quattro errori: app_insicura.py
from datetime import date
from flask import Flask, session

app = Flask(__name__)
# Errore 1: chiave fissa hard-coded con valore debole e nessuna configurazione cookie
app.secret_key = "12345"


@app.route("/login-finto")
def login_finto():
    # Errore 2: salva una password segreta dentro session (che NON è cifrata!)
    session["password_segreta"] = "Admin!2026"
    # Errore 3: salva un oggetto date (non serializzabile direttamente in JSON in modo pulito)
    # e un set Python {"lavoro", "casa"} che manda in crash il serializzatore JSON!
    session["etichette"] = {"lavoro", "casa"}
    session["ultimo_accesso"] = date.today()
    return "Dati salvati"


@app.route("/aggiungi-nota/<testo>")
def aggiungi_nota(testo):
    if "note" not in session:
        session["note"] = []
    # Errore 4: modifica in-place della lista in sessione senza segnalare session.modified = True
    session["note"].append(testo)
    return f"Note attuali: {session['note']}"
```

1. Spiega per ciascuno dei 4 errori cosa va storto (sia a livello di sicurezza sia a livello di eccezioni Python o comportamento silenzioso).
2. Rifattorizza l'app correggendo tutti i problemi:
   - carica `SECRET_KEY` con `os.environ.get(...)` e imposta `SESSION_COOKIE_HTTPONLY = True` e `SESSION_COOKIE_SAMESITE = "Lax"`;
   - rimuovi la password dalla sessione e salva solo un dato innocuo come `session["utente"] = "mario"`;
   - usa solo tipi JSON serializzabili (`list` al posto di `set`, stringa ISO `date.today().isoformat()` al posto di `date`);
   - aggiungi `session.modified = True` dopo `.append(...)` (oppure riassegna la lista) e usa una route `POST /reset` con `session.clear()`.

*Indizio*: in Python, `set` non è serializzabile in JSON (`TypeError: Object of type set is not JSON serializable`).

[Vai alla soluzione](soluzioni.md#soluzione-4)
