# Risposte alle domande

## Risposta 1
Ha torto perché la `session` predefinita di Flask è **firmata, non cifrata**.  
La firma garantisce solo che nessuno possa *modificare* il valore senza conoscere `SECRET_KEY`, ma tutto il contenuto è semplicemente codificato in Base64: chiunque apra i DevTools (o intercetti il proprio cookie) può decodificarlo in pochi secondi e leggere `db_pass` in chiaro! Non bisogna mai mettere password o dati segreti nella sessione lato client.

[Torna alla domanda](teoria.md#domanda-1)

---

## Risposta 2
- Con **`session.permanent = False`** (default): il cookie `session` è un cookie di sessione del browser; appena l'utente chiude completamente il browser, il cookie viene cancellato e al riavvio torna al tema di default.
- Con **`session.permanent = True`**: Flask aggiunge al cookie un'età massima (`Max-Age` / `Expires` basata su `PERMANENT_SESSION_LIFETIME`, di default 31 giorni), quindi il tema scuro viene ricordato anche chiudendo e riaprendo il browser nei giorni successivi.

[Torna alla domanda](teoria.md#domanda-2)

---

## Risposta 3
Serve una **sessione lato server** (ad esempio salvata su Redis o database).  
La sessione lato client di Flask ha un limite di circa **4 KB** (quindi non può contenere 50 KB) e, finché non scade il cookie sul browser dell'utente, il server non può "cancellare" la sessione di un singolo utente specifico. Con la sessione lato server, invece, nel cookie viaggia solo un ID e il server può sia conservare 50 KB sia eliminare immediatamente la sessione dal database/Redis.

[Torna alla domanda](teoria.md#domanda-3)

---

## Risposta 4
Funziona perché Flask inietta automaticamente alcune variabili globali — tra cui **`session`**, `request` e `url_for` — nel contesto di tutti i template Jinja2.  
Se un nuovo utente non ha mai visitato `/preferenze`, la chiave `'tema'` non esiste in `session`, quindi `session.get('tema', 'chiaro')` restituisce il valore di default `'chiaro'`, applicando al `<body>` la classe `tema-chiaro`.

[Torna alla domanda](teoria.md#domanda-4)
