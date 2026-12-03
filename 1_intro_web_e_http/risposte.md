# Risposte alle domande

## Risposta 1
Al server arrivano: **path** (`/task/3`) e **query string** (`ordine=scadenza`), oltre agli header (tra cui `Host: localhost:5000`). Il **fragment** (`#fine`) invece resta **solo nel browser** e non viene mai inviato al server.

[Torna alla domanda](teoria.md#domanda-1)

---

## Risposta 2
Non necessariamente. Un server **dinamico** genera la risposta al momento della richiesta: può includere l'ora corrente, dati diversi per ciascun utente, o leggere informazioni aggiornate. Due richieste allo stesso URL possono quindi produrre HTML diverso.

[Torna alla domanda](teoria.md#domanda-2)

---

## Risposta 3
Se dimentichiamo `self.end_headers()`, il server non invia la riga vuota che separa gli header dal body. Il browser o `curl` non riuscirà a distinguere dove finiscono gli header e dove inizia l'HTML, causando una risposta malformata o un errore di visualizzazione.

[Torna alla domanda](teoria.md#domanda-3)

---

## Risposta 4
- `404 Not Found` è un errore **del client** (famiglia `4xx`): il client ha richiesto un URL che non esiste sul server.
- `500 Internal Server Error` è un errore **del server** (famiglia `5xx`): la richiesta del client era valida, ma il codice sul server ha avuto un problema interno (ad esempio un'eccezione Python non gestita).

[Torna alla domanda](teoria.md#domanda-4)
