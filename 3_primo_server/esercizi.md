# Esercizi: La prima app

## Esercizio 1
**Modificare la pagina HTML della Todo List e leggere i log**

Parti dal file minimo `app.py` nella cartella `todolist`:

```python
# File di partenza: app.py
from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    return "<h1>Funziona tutto</h1>"
```

1. Sostituisci la stringa restituita da `home()` con una seconda stringa HTML che contenga almeno un titolo e un paragrafo per la Todo List (ad esempio `<h1>Todo List</h1><p>Server Flask attivo.</p>`).
2. Avvia il server dal terminale con `flask --app app run --debug`.
3. Esegui due richieste consecutive con `curl -i`: prima verso `http://127.0.0.1:5000/`, poi verso `http://127.0.0.1:5000/inesistente`.
4. Osserva le due righe di log stampate nel terminale di Flask e annota il significato di IP, timestamp, metodo/path e status code per entrambe.

*Indizio 1*: per avviare `curl` mentre il server Flask resta aperto, apri un secondo terminale dentro la stessa cartella o scheda.  
*Indizio 2*: una route non registrata con `@app.route(...)` restituisce automaticamente `404`.

[Vai alla soluzione](soluzioni.md#soluzione-1)

---

## Esercizio 2
**Predire l'output prima di eseguire, poi confrontare**

Leggi con attenzione il seguente file `app_test.py` **senza eseguirlo subito**:

```python
# File: app_test.py
from flask import Flask

app = Flask(__name__)


@app.route("/")
def indice_todolist():
    return f"<h1>{stato_server}</h1>"


print("Mappa URL:", app.url_map)
```

Prima di avviare qualsiasi comando, fai le tue **previsioni** su questi 4 punti:
1. Cosa stamperà `print("Mappa URL:", app.url_map)` al momento del caricamento?
2. Se provi ad avviare il server scrivendo semplicemente `flask run` (senza `--app app_test`), cosa succederà?
3. Quando avvii correttamente con `flask --app app_test run` ed esegui `curl -i http://127.0.0.1:5000/`, quale **status code** riceverai?
4. Quale tipo di eccezione Python comparirà nell'ultima riga del **traceback** nel terminale?

Dopo aver dato le risposte, esegui i comandi e confronta ogni previsione con l'output reale.

[Vai alla soluzione](soluzioni.md#soluzione-2)

---

## Esercizio 3
**Cambiare porta e `Content-Type`, verificare con `curl -i`**

Partendo da `app.py` della cartella `todolist`:

```python
# File di partenza: app.py
from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    return "<h1>Funziona tutto</h1>"
```

1. Modifica il valore restituito da `home()` affinché la risposta contenga solo testo semplice `"Todo List: server attivo sulla porta 5001"` e l'header `Content-Type` diventi `text/plain; charset=utf-8` (invece del predefinito `text/html; charset=utf-8`).
2. Avvia il server sulla porta **5001** in modalità debug.
3. Verifica con `curl -i http://127.0.0.1:5001/` che:
   - il server risponda sulla nuova porta;
   - lo status code sia `200 OK`;
   - l'header `Content-Type` sia esattamente `text/plain; charset=utf-8`.

*Indizio 1*: per cambiare porta da riga di comando si usa `--port 5001`, in alternativa prova ad usare il metodo `run()` dell'istanza di flask.  
*Indizio 2*: una view può restituire una tupla `(body, status, headers)` come `return "testo", 200, {"Content-Type": "text/plain; charset=utf-8"}`.

[Vai alla soluzione](soluzioni.md#soluzione-3)

---

## Esercizio 4
**Riepilogo completo: da file personalizzato a debug, reloader e correzione del traceback**

Crea nella cartella `todolist` un nuovo file chiamato `todo_server.py` contenente questo codice iniziale con un errore intenzionale:

```python
# File: todo_server.py
from flask import Flask

app = Flask(__name__)


@app.route("/")
def pagina_iniziale():
    # Errore intenzionale: dividiamo per zero per simulare un bug
    totale_task = 5 / 0
    return f"<h1>Todo List ({totale_task} task)</h1>"
```

Esegui in ordine questi passaggi:
1. Avvia `todo_server.py` sulla porta `5050` con la modalità `--debug` attiva.
2. Visita `http://127.0.0.1:5050/` con `curl -i` (o dal browser) e osserva lo status code `500` e il **traceback** nel terminale.
3. Leggi il traceback **dal basso verso l'alto**, individuando: nome dell'eccezione, file, numero di riga e istruzione responsabile.
4. Senza chiudere il server, correggi `todo_server.py` impostando `totale_task = 3` (o restituendo `<h1>Todo List (3 task)</h1>` con un paragrafo descrittivo) e salva il file.
5. Verifica nel terminale che il **reloader** abbia riavviato automaticamente l'applicazione e ripeti `curl -i http://127.0.0.1:5050/` per confermare la risposta `200 OK` e il `Content-Type: text/html; charset=utf-8`.

*Indizio 1*: ricorda che il file non si chiama `app.py`, quindi il flag `--app` è obbligatorio.  
*Indizio 2*: osserva nel terminale la riga `* Detected change in ...` appena salvi il file corretto.

[Vai alla soluzione](soluzioni.md#soluzione-4)
