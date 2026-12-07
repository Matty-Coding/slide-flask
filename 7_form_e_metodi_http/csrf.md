# Cross-Site Request Forgery (CSRF)

Il `Cross-Site Request Forgery (CSRF)` ("falsificazione di richiesta tra siti") è una vulnerabilità di sicurezza che permette a un sito esterno malevolo di far eseguire azioni indesiderate al browser di un utente autenticato su un'altra applicazione, sfruttando i cookie salvati automaticamente dal browser.

In questo capitolo abbiamo visto come ricevere dati tramite form `POST` (`request.form`). Quando l'utente è già autenticato (cioè ha un cookie di sessione attivo), il browser **allega automaticamente quel cookie** a ogni richiesta diretta al nostro server — anche se la richiesta parte da un altro sito.

Vediamo come funziona questo attacco su Flask e come prevenirlo.

Costruiamo una piccola app Flask di esempio con una route vulnerabile e una protetta da token CSRF:

```html
<!-- templates/index.html -->
<!doctype html>
<html lang="it">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Homepage | CSRF</title>
  </head>
  <body>
    <h1>Todo List</h1>

    <h2>Task</h2>
    <ul>
      {% for task in tasks %}
      <li>{{ task }}</li>
      {% endfor %}
    </ul>

    <h2>Form vulnerabile</h2>
    <form action="{{ url_for('nuova_vulnerabile') }}" method="post">
      <input type="text" name="titolo" />
      <button type="submit">Aggiungi</button>
    </form>

    <h2>Form sicura</h2>
    <form action="{{ url_for('nuova_sicura') }}" method="post">
      <input type="hidden" name="csrf_token" value="{{ csrf_token }}" />
      <input type="text" name="titolo" />
      <button type="submit">Aggiungi</button>
    </form>
  </body>
</html>
```

```html
<!-- attacker/premio.html -->
<!doctype html>
<html lang="it">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Premio | Sito Malevolo</title>
  </head>
  <body>
    <h1>Complimenti, hai vinto un premio!</h1>
    <!-- form con post all'url di flask -->
    <form action="http://127.0.0.1:5000/nuova-vulnerabile" method="post">
      <input type="hidden" name="titolo" value="Task creato a tua insaputa!" />
      <button>Ritira il premio</button>
    </form>
  </body>
</html>
```

```html
<!-- attacker/premio-sicura.html -->
<!doctype html>
<html lang="it">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Premio sicuro | Sito Malevolo</title>
  </head>
  <body>
    <h1>Complimenti, hai vinto un altro premio!</h1>
    <!-- stessa form, ma verso la route protetta e senza csrf_token -->
    <form action="http://127.0.0.1:5000/nuova-sicura" method="post">
      <input type="hidden" name="titolo" value="Task truffa" />
      <button>Ritira il premio</button>
    </form>
  </body>
</html>
```

```html
<!-- attacker/auto.html -->
<!doctype html>
<html lang="it">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>AutoSubmit | Sito Malevolo</title>
  </head>
  <body>
    <form
      id="truffa"
      action="http://127.0.0.1:5000/nuova-vulnerabile"
      method="post"
    >
      <input type="hidden" name="titolo" value="Task automatico!" />
    </form>
    <script>
      document.getElementById("truffa").submit();
    </script>
  </body>
</html>
```

```python
# app.py
import secrets
from flask import Flask, request, make_response, render_template
from markupsafe import escape

app = Flask(__name__)

# Simuliamo una lista di task.
# TOKEN_VALIDO è unico e si rigenera a ogni riavvio: è una semplificazione.
# Flask-WTF (Capitolo 11) ne genera uno per ogni sessione.
tasks = ["Studiare Flask"]
TOKEN_VALIDO = secrets.token_hex(16)


@app.route("/")
def home():
    return render_template("index.html", tasks=tasks, csrf_token=TOKEN_VALIDO)


@app.route("/login-demo")
def login_demo():
    """Simula il login impostando un cookie di sessione nel browser."""
    resp = make_response("<h1>Login effettuato! Ora hai il cookie attivo.</h1>")

    # cookie semplificato a scopo dimostrativo
    resp.set_cookie("utente", "Mario")
    return resp


@app.route("/login-protetto")
def login_protetto():
    """Come /login-demo, ma il cookie ha gli attributi HttpOnly e SameSite."""
    resp = make_response("<h1>Login effettuato! Cookie protetto.</h1>")
    resp.set_cookie("utente", "Mario", httponly=True, samesite="Lax")
    return resp


@app.route("/nuova-vulnerabile", methods=["POST"])
def nuova_vulnerabile():
    """VULNERABILE: controlla solo il cookie, non la provenienza della form."""
    if request.cookies.get("utente") != "Mario":
        return "Non autorizzato", 401

    titolo = request.form.get("titolo", "")
    tasks.append(titolo)
    print("TASK AGGIUNTO:", titolo)
    # escape: il titolo arriva dall'utente, quindi evitiamo anche l'XSS (Capitolo 6)
    return f"<h1>Task '{escape(titolo)}' aggiunto da {request.cookies.get('utente')}!</h1>"


@app.route("/nuova-sicura", methods=["POST"])
def nuova_sicura():
    """SICURA: oltre al cookie, verifica il CSRF token segreto nella form."""
    if request.cookies.get("utente") != "Mario":
        return "Non autorizzato", 401

    token_ricevuto = request.form.get("csrf_token", "")
    if token_ricevuto != TOKEN_VALIDO:
        return "CSRF token mancante o non valido!", 403

    titolo = request.form.get("titolo", "")
    tasks.append(titolo)
    return f"<h1>Task '{escape(titolo)}' aggiunto in sicurezza!</h1>"
```

### Avvio della demo

Abbiamo due "siti" diversi, quindi due cartelle e due server:

```text
progetto_csrf/
├── app/            ← la nostra Todo List (porta 5000)
│   ├── app.py
│   └── templates/
│       └── index.html
└── attacker/       ← il "sito malevolo" (porta 8001)
    ├── premio.html
    ├── premio-sicura.html
    └── auto.html
```

1. Nella cartella dell'app: `flask run`
2. Nella cartella `attacker/`: `python -m http.server 8001`
3. Usa **`127.0.0.1`** per entrambi i server, cambiando solo la porta. L'unica eccezione è la prova di `SameSite`, alla fine del capitolo.

> **Nota**: nei casi 1, 2 e 4 simuliamo il browser con **Thunder Client**: il cookie lo scriviamo noi a mano. Nel caso 3 è invece il **browser** a inviarlo da solo, ed è proprio questo il cuore dell'attacco.

### Caso 1 — richiesta legittima dalla nostra app

L'utente Mario ha effettuato il login (`/login-demo`) e invia il form direttamente dalla nostra Todo List.

| Campo | Valore |
|---|---|
| Richiesta | `POST http://127.0.0.1:5000/nuova-vulnerabile` |
| Headers | `Cookie: utente=Mario` |
| Body (Form-encode) | `titolo` = `Fare la spesa` |
| Risposta | `200 OK`: `<h1>Task 'Fare la spesa' aggiunto da Mario!</h1>` |

Il server riceve il cookie `utente=Mario` e il campo `titolo`, quindi aggiunge il task normalmente. Apri `http://127.0.0.1:5000/` nel browser: il task compare nell'elenco.

<details>
<summary>Stessa richiesta con curl</summary>

```bash
# Simuliamo il browser di Mario che invia il cookie insieme al form POST
curl -i -b "utente=Mario" -X POST -d "titolo=Fare la spesa" http://127.0.0.1:5000/nuova-vulnerabile
```

```text
HTTP/1.1 200 OK
<h1>Task 'Fare la spesa' aggiunto da Mario!</h1>
```

</details>

### Caso 2 — richiesta da sito esterno senza cookie

Un attaccante prova a inviare una `POST` verso `/nuova-vulnerabile` senza che la vittima abbia effettuato il login (o senza cookie).

| Campo | Valore |
|---|---|
| Richiesta | `POST http://127.0.0.1:5000/nuova-vulnerabile` |
| Headers | nessun `Cookie` |
| Body (Form-encode) | `titolo` = `Task falso` |
| Risposta | `401 UNAUTHORIZED`: `Non autorizzato` |

> **Nota**: se Thunder Client rinvia da solo un cookie salvato in precedenza, la richiesta riceverà `200` invece di `401`. In quel caso elimina il cookie da **Cookies → Manage Cookies**.

<details>
<summary>Stessa richiesta con curl</summary>

```bash
curl -i -X POST -d "titolo=Task falso" http://127.0.0.1:5000/nuova-vulnerabile
```

```text
HTTP/1.1 401 UNAUTHORIZED
Non autorizzato
```

</details>

---

> *In conclusione la protezione attuale in cosa consiste? Risulta essere sufficiente? Perchè?*

### Caso 3 — attacco CSRF (sito esterno + cookie attivo)

Ora immaginiamo che Mario sia loggato su `http://127.0.0.1:5000` (ha il cookie `utente=Mario` nel browser) e, in un'altra scheda, apre un sito malevolo `http://sito-truffa.example`. Quel sito è la pagina `attacker/premio.html` che abbiamo scritto sopra: per la demo la serviamo noi dalla porta 8001.

Passaggi:

1. Apri `http://127.0.0.1:5000/login-demo`: il browser salva il cookie `utente=Mario`.
2. Apri `http://127.0.0.1:8001/premio.html`.
3. Apri DevTools → **Network** e spunta **Preserve log**, altrimenti la navigazione cancella le richieste.
4. Clicca sul bottone con la scritta "Ritira il premio".
5. Guarda la richiesta `POST /nuova-vulnerabile`: negli headers trovi `Cookie: utente=Mario` e `Origin` con la porta 8001. Il terminale stampa `TASK AGGIUNTO`.
6. Apri `http://127.0.0.1:5000/`: il task "Task creato a tua insaputa!" è nell'elenco.

Cos'è successo:

1. Il browser ha inviato la `POST` a `http://127.0.0.1:5000/nuova-vulnerabile`.
2. Poiché la richiesta è diretta a `127.0.0.1:5000`, **il browser ha allegato automaticamente il cookie `utente=Mario`**.
3. Il server ha visto una `POST` valida con il cookie giusto e ha aggiunto `"Task creato a tua insaputa!"` alla Todo List di Mario.

**Domanda**: chi ha inviato quel cookie, Mario o il browser?

<details>
<summary>E se la vittima non cliccasse nemmeno sul pulsante? (Auto-submit con JavaScript)</summary>

Un attaccante non ha nemmeno bisogno di convincere l'utente a cliccare: può inviare il form automaticamente appena la pagina viene aperta, con una riga di JavaScript (è la pagina `attacker/auto.html`).

Apri `http://127.0.0.1:8001/auto.html` da loggato: il task "Task automatico!" viene creato senza nessun click.

Per questo motivo non bisogna mai usare richieste `GET` per modificare dati (es. `/elimina/1` con un semplice link `<a>` o `<img src="...">`) e non bisogna mai fidarsi dei soli cookie per autorizzare una `POST`.

</details>

---

### Caso 4 — la route protetta dal CSRF token

Vediamo lo stesso attacco contro la route protetta `/nuova-sicura`, che richiede un **CSRF token**. La form legittima è generata dal **nostro** server (è quella di `templates/index.html`):

```html
<!-- Form autentica generata dal NOSTRO server -->
<form action="/nuova-sicura" method="post">
    <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
    <input type="text" name="titolo">
    <button type="submit">Aggiungi</button>
</form>
```

**Prima senza browser**:

| Passo | Richiesta | Risposta |
|---|---|---|
| `1` | `POST /nuova-sicura`, Header `Cookie: utente=Mario`, solo `titolo` | `403 FORBIDDEN`: `CSRF token mancante o non valido!` |
| `2` | `GET /`: copia il valore di `csrf_token` dal body | HTML della pagina |
| `3` | `POST /nuova-sicura`, Header `Cookie`, `titolo` e `csrf_token` | `200 OK`: `Task ... aggiunto in sicurezza!` |

Il token cambia a ogni riavvio del server.

**Poi nel browser**: da loggato, apri `http://127.0.0.1:8001/premio-sicura.html` e clicca. Il sito truffa non conosce `TOKEN_VALIDO`, quindi la risposta è `403 CSRF token mancante o non valido!`. Poi usa la "Form sicura" su `http://127.0.0.1:5000/`: funziona. Con `Ctrl+U` puoi vedere il campo nascosto `csrf_token` nel sorgente.

<details>
<summary>Stessa richiesta (senza token) con curl</summary>

```bash
curl -i -b "utente=Mario" -X POST -d "titolo=Task truffa" http://127.0.0.1:5000/nuova-sicura
```

```text
HTTP/1.1 403 FORBIDDEN
CSRF token mancante o non valido!
```

</details>

#### Perché l'attaccante non può copiare il token

Apri la pagina `http://127.0.0.1:8001/premio.html`, poi nella console del browser scrivi:

```js
fetch("http://127.0.0.1:5000/");
```

Il browser blocca la lettura della risposta con un errore **CORS**: una pagina di un'altra origine può far *inviare* una richiesta, ma non può *leggere* la pagina con il token.

> **Pericolo**: il browser invia i cookie **automaticamente** per dominio di destinazione, non importa da quale sito parta la richiesta (a meno di specificare un valore per l'attributo *SameSite* dei cookie). Se il server controlla solo il cookie, non può distinguere una `POST` fatta dalla tua pagina da una fatta da un sito esterno.

> **Regola pratica**: ogni form `POST` che modifica dati deve includere un **CSRF token** segreto e imprevedibile (`<input type="hidden" name="csrf_token" value="...">`). Un sito esterno può *inviare* i cookie, ma non può *leggere* il token generato dal tuo server. Lo vedremo con **`Flask-WTF`**, che genera e verifica questo token automaticamente per tutte le form.

---

## Difesa su più livelli

Oltre al **CSRF token** nelle form, puoi rafforzare i cookie con `set_cookie()` usando l'attributo `samesite`:

1. **CSRF token (difesa principale)**: verifica che la richiesta provenga davvero da una form generata dal nostro server.
2. **Cookie con `samesite="Lax"` (difesa aggiuntiva)**: indica al browser di **non inviare il cookie** nelle richieste `POST` avviate da siti esterni.

```python
resp = make_response("<h1>Login effettuato</h1>")
# httponly=True impedisce a js di leggere il cookie, limitando i danni di un attacco XSS;
# samesite="Lax" aiuta a bloccare richieste POST cross-site
resp.set_cookie("utente", "Mario", httponly=True, samesite="Lax")
```

### Prova di `SameSite`

Usiamo la route `/login-protetto`, che imposta il cookie con questi attributi.

1. Apri `http://127.0.0.1:5000/login-protetto`. In DevTools → Application → Cookies, **HttpOnly** è spuntato e **SameSite** è `Lax`.
2. Apri `http://localhost:8001/premio.html` (host diverso) e clicca: la risposta è `401 Non autorizzato`. Il browser non ha inviato il cookie.
3. Apri `http://127.0.0.1:8001/premio.html` (stesso host) e clicca: il task viene creato.

Conta l'**host**, non la porta: `127.0.0.1:5000` e `127.0.0.1:8001` sono lo stesso sito, mentre `localhost` e `127.0.0.1` sono siti diversi.

<details>
<summary>Nota per chi prova da solo</summary>

Un cookie **senza** `samesite` esplicito viene trattato da Chrome come `Lax`, ma per i primi due minuti dopo la creazione una `POST` tra siti diversi lo porta comunque. Per questo la prova usa `/login-protetto`, con `samesite` impostato in modo esplicito.

</details>