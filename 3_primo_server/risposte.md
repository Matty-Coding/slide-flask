# Risposte alle domande

## Risposta 1
Senza il decoratore `@app.route("/")`, `app.url_map` risulterebbe **vuota** (`Map([])`), perché la funzione `home` non è stata registrata per nessun percorso URL.  
Visitando `http://127.0.0.1:5000/`, Flask non troverebbe nessuna regola corrispondente a `'/'` e restituirebbe **`404 Not Found`**.

[Torna alla domanda](teoria.md#domanda-1)

---

## Risposta 2
**No**, non può aprirla. Di default, `flask run` mette il server in ascolto solo sull'indirizzo `127.0.0.1` (*loopback* / `localhost`), che accetta connessioni esclusivamente dallo stesso computer su cui è avviato. Perché sia raggiungibile sulla rete locale serve avviare esplicitamente con `--host 0.0.0.0`.

[Torna alla domanda](teoria.md#domanda-2)

---

## Risposta 3
**WSGI** (*Web Server Gateway Interface*, PEP 3333) esiste per creare uno **standard comune** tra server web e applicazioni/framework Python.  
Il vantaggio pratico per chi usa Flask è la **portabilità**: puoi scrivere e provare la tua applicazione in locale con il server di sviluppo di Werkzeug e poi eseguirla in produzione su un server WSGI professionale (come Gunicorn o Waitress) senza dover riscrivere il codice dell'app.

[Torna alla domanda](teoria.md#domanda-3)

---

## Risposta 4
Flask trasforma automaticamente la stringa `"Ciao"` in un oggetto `Response` HTTP completo con:
- **Status code**: `200 OK`
- **Header `Content-Type`**: `text/html; charset=utf-8`

[Torna alla domanda](teoria.md#domanda-4)

---

## Risposta 5
Succede perché senza `--debug` il server ha caricato `app.py` in memoria solo all'avvio e non controlla le modifiche ai file (**reloader** disattivo).  
I due modi per risolvere sono:
1. Fermare il server con `Ctrl + C` e riavviarlo manualmente dopo ogni modifica.
2. (Consigliato in sviluppo) Avviare il server con `flask --app app run --debug`, così il reloader riavvia automaticamente il server ogni volta che salvi il file.

[Torna alla domanda](teoria.md#domanda-5)

---

## Risposta 6
I 6 passaggi in ordine sono:
1. **Browser (Client)**: invia la richiesta HTTP `GET / HTTP/1.1` verso `127.0.0.1:5000`.
2. **Server di sviluppo (Werkzeug)**: riceve la richiesta dalla porta `5000` e prepara i dati WSGI (`environ`).
3. **Interfaccia WSGI**: chiama l'istanza `app` di Flask passando `environ` e `start_response`.
4. **Flask (Routing)**: cerca `'/'` dentro `app.url_map` e trova l'associazione alla funzione `home`.
5. **View function (`home`)**: viene eseguita e restituisce la stringa `"<h1>Funziona tutto</h1>"`.
6. **Risposta (`Response` → Server → Browser)**: Flask impacchetta la stringa in una `Response` (`200 OK`, `Content-Type: text/html; charset=utf-8`) e la restituisce tramite WSGI al server, che la invia al browser per mostrarla sullo schermo.

[Torna alla domanda](teoria.md#domanda-6)
