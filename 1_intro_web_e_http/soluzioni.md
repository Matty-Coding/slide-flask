# Soluzioni web e http

## Soluzione 1
Ecco cosa osservare nella scheda **Network** di DevTools visitando `http://example.com`:

1. **Metodo e Status code**: nella scheda *Headers* (Intestazioni) → *General*:
   - `Request Method: GET`
   - `Status Code: 200 OK`
2. **Scomposizione URL**: per `http://localhost:8000/`:
   - **Schema**: `http`
   - **Host**: `localhost:8000`
   - **Path**: `/`
   - **Indirizzo**: `127.0.0.1:8000`
3. **Header `Content-Type`**: nella sezione *Response Headers* troverai:
   - `Content-Type: text/html; charset=UTF-8` (indica al browser che il body è HTML codificato in UTF-8).

[Torna all'esercizio](esercizi.md#esercizio-1)

---

## Soluzione 2
Output tipico di `curl -v http://localhost:8000` spiegato per sezioni:

1. **Righe con `*`**: sono messaggi diagnostici di `curl` (non fanno parte di HTTP). Mostrano la risoluzione DNS (es. `Trying [::1]:8000...`) e l'apertura della connessione TCP (`Connected to example.com`).
2. **Righe con `>`**: è la **richiesta HTTP** inviata da `curl`:
   - `> GET / HTTP/1.1` → metodo (`GET`), path (`/`), versione del protocollo (`HTTP/1.1`).
   - `> Host: example.com` → indica al server quale sito stiamo chiedendo.
   - `> User-Agent: curl/...` → identifica il client.
   - `> Accept: */*` → indica che il client accetta qualsiasi tipo di contenuto.
3. **Righe con `<`**: è la **risposta HTTP** del server:
   - `< HTTP/1.1 200 OK` → status line con codice `200`.
   - `< Content-Type: text/html; charset=UTF-8` e altri header di risposta.
   - Segue una riga vuota, e subito dopo il codice HTML della pagina.

[Torna all'esercizio](esercizi.md#esercizio-2)

