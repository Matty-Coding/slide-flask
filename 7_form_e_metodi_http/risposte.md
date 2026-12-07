# Risposte alle domande

## Risposta 1
Scegli **`method="get"`**. Filtrare l'elenco dei task è un'operazione di sola lettura (idempotente, non modifica dati sul server), e con `GET` i parametri finiscono nella query string (es. `/?stato=attivi`), permettendo all'utente di copiare e condividere l'URL filtrato o salvarlo nei preferiti.

[Torna alla domanda](teoria.md#domanda-1)

---

## Risposta 2
Perché gli attributi HTML5 (`required`, `maxlength="50"`) vengono eseguiti solo nel browser lato client e possono essere aggirati in pochi secondi modificando il DOM dai DevTools oppure inviando una richiesta `POST` diretta con `curl`. La **validazione lato server in Python** è l'unica che garantisce davvero che i dati ricevuti rispettino le regole prima di essere elaborati o salvati.

[Torna alla domanda](teoria.md#domanda-2)

---

## Risposta 3
Con il pattern **PRG**, l'ultima richiesta ricevuta dal browser dopo il redirect `302` è stata `GET /` (non `POST /nuova`).  
Quando l'utente preme F5, il browser ripete quindi solo `GET /` per ricaricare la pagina di elenco e **non viene aggiunto alcun nuovo task** (zero duplicati).

[Torna alla domanda](teoria.md#domanda-3)

---

## Risposta 4
- Quando la validazione **riesce**, il task è stato salvato: facciamo **`redirect(url_for("elenco"))`** per applicare il pattern PRG ed evitare che un refresh del browser reinvii la `POST` creando un duplicato.
- Quando la validazione **fallisce**, nessun dato è stato salvato e vogliamo mostrare subito i messaggi di errore nella form conservando i valori appena digitati dall'utente (`titolo`, `scadenza`) passandoli a `render_template(...)`.

[Torna alla domanda](teoria.md#domanda-4)

---

## Risposta 5
Perché segnare un task come completato **modifica lo stato** sul server (non è un'operazione di sola lettura): secondo HTTP, le modifiche di stato non devono mai avvenire tramite `GET` (un link `<a>`), perché i browser, i prefetch automatici o i motori di ricerca seguono i link `GET` liberamente e un refresh o un clic accidentale ripeterebbe l'azione. Una `<form method="post">` associata a `methods=["POST"]` e al pattern PRG protegge da attivazioni involontarie via `GET` e dal doppio invio.

[Torna alla domanda](teoria.md#domanda-5)
