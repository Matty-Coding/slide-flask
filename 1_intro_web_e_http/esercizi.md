# Esercizi web e http

## Esercizio 1
**Leggere una richiesta e una risposta HTTP in DevTools**

Avvia un server locale con python:

```bash
python -m http.server 8000
```

Apri il browser, attiva gli Strumenti per sviluppatori (DevTools → scheda **Network** / Rete) e visita `http://localhost:8000`

Seleziona la prima richiesta nella lista e annota:
1. Il **metodo** HTTP usato e lo **status code** ricevuto.
2. L'**URL** richiesto, scomponendolo in schema, host e path.
3. Il valore dell'header `Content-Type` nella risposta.

*Indizio*: se la lista è vuota, ricarica la pagina (`F5`) dopo aver aperto la scheda Network.

[Vai alla soluzione](soluzioni.md#soluzione-1)

---

## Esercizio 2
**Analizzare `curl -v` riga per riga**

Esegui dal terminale il comando:

```bash
curl -v http://localhost:8000/
```

Osserva l'output e spiega brevemente il significato di:
1. Le righe che iniziano con `*` (informazioni di connessione).
2. Le righe che iniziano con `>` (richiesta inviata dal client).
3. Le righe che iniziano con `<` (risposta ricevuta dal server).

*Indizio*: fai attenzione alla riga vuota dopo gli header `<`: cosa inizia subito dopo?

[Vai alla soluzione](soluzioni.md#soluzione-2)
