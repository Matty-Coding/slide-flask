# Risposte alle domande

## Risposta 1
Nella versione con Flask spariscono tutte le operazioni manuali di basso livello:
- `send_response(200)` (impostazione manuale dello status code)
- `send_header(...)` ed `end_headers()` (scrittura e chiusura manuale degli header)
- `self.wfile.write(...encode("utf-8"))` (scrittura manuale del body e conversione in byte)

Basta restituire la stringa `"<h1>Ciao</h1>"` e Flask costruisce la risposta HTTP completa.

[Torna alla domanda](teoria.md#domanda-1)

---

## Risposta 2
La funzione `saluta()` **non verrà mai eseguita** da Flask. Senza `@app.route(...)`, Flask non sa a quale URL associare quella funzione, quindi se un client visita il sito riceverà un errore `404 Not Found` (risorsa non trovata).

[Torna alla domanda](teoria.md#domanda-2)

---

## Risposta 3
**Django** è il più adatto: segue la filosofia *batteries-included* e offre già integrati ORM, gestione utenti e pannello di amministrazione pronto all'uso, senza dover scegliere e configurare librerie esterne una per una.

[Torna alla domanda](teoria.md#domanda-3)

---

## Risposta 4
Nel campo **`Requires:`**, che elenca le dipendenze dirette di Flask (come `Werkzeug`, `Jinja2`, `Click`, `itsdangerous`, `MarkupSafe`, `blinker`).

[Torna alla domanda](teoria.md#domanda-4)

---

## Risposta 5
- **Batteries-included (Django)**: include tutto di serie (ORM, admin, autenticazione, form) seguendo convenzioni predefinite.
- **Micro-framework (Flask)**: fornisce solo il nucleo essenziale per il web (routing, richieste/risposte, template, sessioni) e lascia allo sviluppatore la scelta esplicita delle estensioni da aggiungere quando servono.

[Torna alla domanda](teoria.md#domanda-5)
