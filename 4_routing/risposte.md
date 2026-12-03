# Risposte alle domande

## Risposta 1
- Con `@app.route("/progetto")` (senza slash finale), una richiesta a `/progetto/` riceve **`404 Not Found`** perché Flask tratta gli URL senza slash come file singoli e non applica redirect.
- Con `@app.route("/progetto/")` (con slash finale), una richiesta a `/progetto` viene reindirizzata automaticamente (es. **`308 Permanent Redirect`**) verso `/progetto/`, per mantenere un URL canonico unico.

[Torna alla domanda](teoria.md#domanda-1)

---

## Risposta 2
All'avvio del server **non succede alcun errore**, perché Python controlla i parametri solo quando la funzione viene chiamata.  
Appena un client visita `/utente/anna`, Flask cerca di chiamare `profilo(username="anna")`, ma la funzione accetta solo `nome`: Python solleva **`TypeError: profilo() got an unexpected keyword argument 'username'`** e il server risponde **`500 Internal Server Error`**.

[Torna alla domanda](teoria.md#domanda-2)

---

## Risposta 3
Usiamo `url_for("task", id=3)` perché così l'URL è legato al **nome logico dell'endpoint** e non al percorso testuale: se in futuro cambiamo `@app.route("/task/<int:id>")` in `@app.route("/attivita/<int:id>")`, tutti i link si aggiornano automaticamente senza rischiare link rotti (`404`).  
Se passi a `url_for` un nome di endpoint inesistente, Flask solleva un'eccezione **`werkzeug.routing.exceptions.BuildError`**.

[Torna alla domanda](teoria.md#domanda-3)

---

## Risposta 4
- A `GET /task/999`: `999` rispetta il converter `<int:id>`, quindi la view `task(id=999)` **viene eseguita**; non trovando `999` in `TASKS`, chiama `abort(404)` e Flask risponde `404 Not Found`.
- A `GET /task/abc`: `"abc"` non è un intero valido per `<int:id>`, quindi la regola di routing **non combacia** e la funzione `task()` **non viene nemmeno eseguita**; Flask risponde direttamente `404 Not Found`.

[Torna alla domanda](teoria.md#domanda-4)

---

## Risposta 5
Perché per brevità `flask routes` nasconde i metodi `HEAD` e `OPTIONS` aggiunti automaticamente da Flask su ogni route (che invece compaiono in `app.url_map`), mostrando solo i metodi espliciti configurati per la route (di default `GET`).

[Torna alla domanda](teoria.md#domanda-5)

---

## Risposta 6
Da `flask` importiamo `abort`, `redirect` e `url_for`:
- **1.** `abort(404)` dentro `task(id)` quando l'ID non è presente nel dizionario.
- **2.** `redirect(..., code=301)` dentro la view di `/lista`.
- **3.** `url_for("index")` passato come destinazione dentro `redirect(url_for("index"), code=301)`.

[Torna alla domanda](teoria.md#domanda-6)
