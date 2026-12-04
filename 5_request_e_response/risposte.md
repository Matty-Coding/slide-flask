# Risposte alle domande

## Risposta 1
Il programma si blocca immediatamente all'avvio sollevando **`RuntimeError: Working outside of request context.`**.  
Questo accade perché `request` è un **proxy di contesto**: punta alla richiesta HTTP attualmente in corso. Fuori da una view (a livello di modulo, prima che il server riceva qualsiasi richiesta), non esiste nessuna richiesta attiva da leggere.

[Torna alla domanda](teoria.md#domanda-1)

---

## Risposta 2
- `/tasks?limite=5` → `limite` vale **`5`** (tipo `int`).
- `/tasks` → il parametro manca, quindi `limite` vale **`10`** (valore di `default`, tipo `int`).
- `/tasks?limite=tutti` → `"tutti"` non può essere convertito in `int`, quindi `.get(..., type=int)` non va in errore e restituisce il valore di default **`10`** (tipo `int`).

[Torna alla domanda](teoria.md#domanda-2)

---

## Risposta 3
- `return '{"nome": "Todo List"}'` restituisce una normale **stringa** Python: Flask imposta **`Content-Type: text/html; charset=utf-8`**, quindi il client la tratta come testo HTML e non come JSON.
- `return jsonify({"nome": "Todo List"})` serializza i dati Python in formato JSON valido e imposta automaticamente **`Content-Type: application/json`**, restituendo un oggetto `Response` pronto.

[Torna alla domanda](teoria.md#domanda-3)

---

## Risposta 4
Perché una semplice stringa Python (`"<h1>Ciao</h1>"`) non possiede metodi per aggiungere cookie o modificare header. Chiamando `resp = make_response("<h1>Ciao</h1>")` otteniamo invece l'oggetto **`Response`** vero e proprio prima che la view termini, così possiamo chiamare `resp.set_cookie(...)` (che inserisce l'header `Set-Cookie`) e restituire poi `resp`.

[Torna alla domanda](teoria.md#domanda-4)

---

## Risposta 5
Per leggere `"titolo"` inviato nel body di un form `POST`, usiamo **`request.form.get("titolo")`** (non `request.args`).  
Per costruire la risposta JSON con status `201` e header `Location`, usiamo **`jsonify(...)`** combinato con status e header (come tupla o modificando l'oggetto `Response`):

```python
resp = jsonify({"creato": True, "titolo": titolo})
resp.status_code = 201
resp.headers["Location"] = "/tasks/1"
return resp
```

[Torna alla domanda](teoria.md#domanda-5)
