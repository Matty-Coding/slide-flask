# Come funziona il web: client, server, HTTP

## Introduzione

Prima di scrivere una sola riga di Flask, dobbiamo capire **perché** esiste un server web, come comunicano browser e server, e qual è il linguaggio comune che usano per scambiarsi dati: il protocollo HTTP. 

Con queste competenze ogni errore di rete o pagina non trovata avrà una spiegazione logica e precisa.

> Da questo momento in poi, è importante avere solide basi di tutto Python e conoscenze base di come funziona un documento HTML.

---

### Client e server: ruoli e analogia

Sul web esistono due protagonisti principali:

- **Client**: il programma che *chiede* una risorsa (di solito il browser, come Chrome o Firefox, oppure un programma da terminale come `curl`).
- **Server**: il programma che *ascolta* le richieste e *risponde* fornendo la risorsa (una pagina HTML, un'immagine, dei dati).

![client server flow](./assets/client_server_flow.png)

```bash
# Avvia un server web statico integrato in Python sulla porta 8000
python -m http.server 8000
```

Per capire il meccanismo, usiamo l'analogia del ristorante:
- Il **cliente** al tavolo è il **client**: guarda il menu e fa un'ordinazione.
- La **cucina** è il **server**: prepara il piatto richiesto.
- Il **cameriere** trasporta l'ordinazione (la richiesta) e riporta il piatto (la risposta), seguendo regole precise (il protocollo HTTP).

**Dove l'analogia smette di funzionare:**
Al ristorante il cameriere si ricorda chi sei e cosa hai ordinato poco prima. Sul web, invece, il server **non ha memoria** tra una richiesta e l'altra (vedremo tra poco cosa significa *stateless*). Inoltre, in un ristorante la cucina può prendere l'iniziativa di mandarti un antipasto non richiesto; sul web tradizionale, invece, è **sempre il client** a iniziare la comunicazione: il server non può inviare nulla se il client non glielo chiede prima.

---

### Indirizzi: IP, porta, hostname, DNS, localhost

Per far arrivare una richiesta al programma giusto su internet servono tre informazioni:

1. **Indirizzo IP** (*Internet Protocol*): l'identificativo numerico di una macchina sulla rete (es. `93.184.216.34` in IPv4). È come l'indirizzo stradale di un edificio.
2. **Hostname** e **DNS** (*Domain Name System*): ricordare numeri come `93.184.216.34` è scomodo. Usiamo nomi leggibili chiamati **hostname** (es. `example.com`). Il **DNS** è la "rubrica telefonica" di internet che traduce automaticamente l'hostname nell'indirizzo IP corrispondente.
3. **Porta**: su una stessa macchina possono girare molti programmi diversi (un database, un server web, un'app di posta). La **porta** (un numero da `0` a `65535`) identifica *quale programma specifico* su quella macchina deve ricevere la richiesta. È come il numero dell'interno in un palazzo. Le porte standard del web sono `80` (HTTP) e `443` (HTTPS); in sviluppo si usano spesso porte alte come `5000` o `8000`.

![DNS hostname IP](./assets/dns_hostname_ip.png)

```python
# Importa il modulo socket della libreria standard di Python
import socket

# Risolve l'hostname 'example.com' nel suo indirizzo IPv4 tramite DNS
ip = socket.gethostbyname("example.com")

# Stampa l'indirizzo IP ottenuto
print(ip)
```

#### `localhost` e `127.0.0.1`
Quando sviluppiamo sul nostro computer, client (browser) e server (Python) girano sulla **stessa macchina**.
- `127.0.0.1` è l'indirizzo IP speciale di **loopback**: indica sempre "questo stesso computer", senza uscire sulla rete esterna.
- `localhost` è l'hostname che il sistema traduce automaticamente in `127.0.0.1`.

---

### 3. Anatomia di un URL

L'**URL** (*Uniform Resource Locator*) è l'indirizzo completo di una risorsa sul web. Prendiamo un esempio legato alla nostra futura app **Todo List**:

```text
http://localhost:5000/task/3?ordine=scadenza#fine
```

![anatomia url](./assets/anatomia_url.png)

```python
# Importa urlparse dal modulo urllib.parse della libreria standard
from urllib.parse import urlparse

# Analizza un URL completo scomponendolo nelle sue parti
parti = urlparse("http://localhost:5000/task/3?ordine=scadenza#fine")

# Stampa ogni componente dell'URL
print("Schema:", parti.scheme)
print("Host e Porta:", parti.netloc)
print("Path:", parti.path)
print("Query:", parti.query)
print("Fragment:", parti.fragment)
```

Ecco il significato di ogni parte:
- **Schema** (`http`): indica il protocollo da usare (`http` o `https`).
- **Host** (`localhost`): il nome o IP della macchina server.
- **Porta** (`5000`): la porta su cui il server ascolta (se omessa, il browser usa `80` per `http` e `443` per `https`).
- **Path** (`/task/3`): il percorso della risorsa richiesta sul server.
- **Query string** (`ordine=scadenza`): coppie `chiave=valore` dopo il `?`, usate per passare parametri aggiuntivi (filtri, ordinamenti).
- **Fragment** (`#fine`): un segnalibro interno alla pagina. **Nota importante**: il fragment è gestito solo dal browser e **non viene mai inviato al server**.

### Domanda 1
Se apriamo `http://localhost:5000/task/3?ordine=scadenza#fine`, quali parti dell'URL arrivano effettivamente al server e quali restano solo nel browser?

[Vai alla risposta](risposte.md#risposta-1)

---

### 4. HTTP: protocollo testuale request/response e stateless

**HTTP** (*Hypertext Transfer Protocol*) è il protocollo con cui client e server si parlano. Ha tre caratteristiche fondamentali:
1. **Testuale**: i messaggi sono testo leggibile (in HTTP/1.1), non codice binario incomprensibile.
2. **Request / Response**: il client invia una **request** (richiesta), il server elabora e restituisce una **response** (risposta).
3. **Stateless** (senza stato): ogni richiesta è indipendente dalle precedenti. Il server non ricorda chi sei né cosa hai chiesto un secondo fa.

![flusso richiesta e risposta](./assets/flusso_richiesta_risposta.png)

```bash
# Invia una richiesta HTTP mostrando in dettaglio sia la richiesta (>) sia la risposta (<)
curl -v http://127.0.0.1:8000/
```

Ecco come appare una **richiesta HTTP grezza** inviata dal client:

```http
GET /task/3 HTTP/1.1
Host: localhost:5000
User-Agent: Mozilla/5.0
Accept: text/html
```

![richiesta dev tools](./assets/richiesta_dev_tools.png)

```bash
# Mostra gli header della richiesta inviata e della risposta ricevuta
curl -v http://127.0.0.1:8000/
```

Ed ecco la **risposta HTTP grezza** restituita dal server:

```http
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Length: 27

<h1>Funziona tutto</h1>
```

![struttura risposta](./assets/struttura_risposta.png)

```bash
# Invia una richiesta e mostra solo gli header di risposta (-i) seguiti dal body
curl -i http://127.0.0.1:8000/
```

![richieste consecutive](./assets/richieste_consecutive.png)

```bash
# Prima richiesta: il server risponde e chiude il contesto della richiesta
curl -i http://127.0.0.1:8000/
# Seconda richiesta: per il server è come se fosse la prima volta in assoluto
curl -i http://127.0.0.1:8000/
```

---

### 5. Metodi HTTP e idempotenza

La prima parola di ogni richiesta HTTP è il **metodo**, che indica l'*intenzione* del client:

| Metodo | Significato | Esempio nella Todo List | Idempotente? |
|---|---|---|---|
| `GET` | Chiede di **leggere** una risorsa | Visualizzare l'elenco dei task | **Sì** |
| `POST` | Invia dati per **creare** una risorsa o eseguire un'azione | Aggiungere un nuovo task | **No** |
| `PUT` | **Sostituisce** interamente una risorsa esistente | Aggiornare tutti i campi di un task | **Sì** |
| `PATCH` | **Modifica parzialmente** una risorsa | Segnare solo un task come completato | **No** (in generale) |
| `DELETE` | **Elimina** una risorsa | Cancellare un task | **Sì** |

**Cos'è l'idempotenza?**
Un metodo è **idempotente** se eseguire la stessa identica richiesta 1 volta o 10 volte produce lo stesso effetto finale sul server.
- `GET`: leggere un task 10 volte non cambia nulla → idempotente.
- `DELETE`: eliminare il task #3 una volta lo cancella; provare a eliminarlo altre 9 volte lascia il server nello stesso stato (il task #3 non c'è più) → idempotente.
- `POST`: inviare 10 volte la richiesta "crea un nuovo task" crea 10 task diversi → **non** idempotente.

---

### 6. Status code

La prima riga della risposta HTTP contiene lo **status code**, un numero a 3 cifre che riassume l'esito della richiesta. È diviso in famiglie:

| Categoria | Codici |
| :--- | :--- |
| **2xx Successo** | `200` *OK*<br>`201` *Created*<br>`204` *No Content* |
| **3xx Reindirizzamento** | `301` *Moved Permanently*<br>`302` *Found*<br>`304` *Not Modified* |
| **4xx Errore del Client** | `400` *Bad Request*<br>`401` *Unauthorized*<br>`403` *Forbidden*<br>`404` *Not Found*<br>`405` *Method Not Allowed*<br>`409` *Conflict*<br>`422` *Unprocessable Entity*<br>`429` *Too Many Requests* |
| **5xx Errore del Server** | `500` *Internal Server Error*<br>`502` *Bad Gateway*<br>`503` *Service Unavailable*<br>`504` *Gateway Timeout* |

```bash
# Stampa solo il codice di stato HTTP restituito dal server per una pagina inesistente
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/inesistente
```

---

### 7. Header principali e body

Sia la richiesta sia la risposta sono divise in due parti separate da una riga vuota:
1. **Header**: metadati nel formato `Chiave: Valore`.
2. **Body** (opzionale): il contenuto vero e proprio (es. il codice HTML della pagina, oppure i dati inviati da un form).

Tre header fondamentali da conoscere:
- `Content-Type`: indica il formato dei dati nel body (es. `text/html; charset=utf-8` per HTML, `application/json` per JSON). Senza questo header, il browser non sa come interpretare i byte ricevuti.
- `Location`: usato nelle risposte `3xx` per indicare al browser il nuovo URL verso cui reindirizzare.
- `Cookie`: usato dal client per inviare al server piccoli dati salvati in precedenza (lo approfondiremo nel Capitolo 8 per gestire le sessioni).

---

### 8. Contenuto statico vs dinamico

- **Contenuto statico**: file già pronti su disco (`index.html`, `style.css`, immagini). Il server legge il file e lo manda identico a tutti gli utenti.
- **Contenuto dinamico**: la risposta viene **generata al momento** da un programma (es. Python) in base a chi la chiede, all'ora corrente o ai dati salvati.

Nella nostra **Todo List**, l'elenco dei task cambia ogni volta che aggiungiamo o completiamo un'attività: non possiamo scrivere a mano un file HTML diverso per ogni utente. Serve codice che generi l'HTML dinamicamente.

![SSG vs SSR](./assets/ssg_ssr.png)

```python
# Esempio concettuale: il server genera una risposta diversa a ogni richiesta usando l'ora corrente
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer


class HandlerDinamico(BaseHTTPRequestHandler):
    # Metodo chiamato automaticamente ad ogni richiesta GET
    def do_GET(self):
        # Invia lo status code 200 OK
        self.send_response(200)
        # Indica al browser che la risposta è testo HTML in UTF-8
        self.send_header("Content-Type", "text/html; charset=utf-8")
        # Chiude la sezione degli header
        self.end_headers()
        # Ottiene l'ora attuale come stringa
        ora = datetime.now().strftime("%H:%M:%S")
        # Costruisce il body HTML dinamico e lo converte in byte
        corpo = f"<h1>Sono le {ora}</h1>".encode("utf-8")
        # Scrive il body nella risposta
        self.wfile.write(corpo)


# Avvia il server sulla porta 8000 (CTRL+C per fermarlo)
if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8000), HandlerDinamico).serve_forever()
```

### Domanda 2
Se due utenti aprono lo stesso URL nello stesso momento su un server dinamico, vedranno sempre la stessa identica pagina? Perché?

[Vai alla risposta](risposte.md#risposta-2)

---

### 9. Web server vs applicazione web

Spesso si usa la parola "server" per indicare cose diverse. Facciamo chiarezza:
- **Web server** (es. Nginx, Apache, o `python -m http.server`): è un programma ottimizzato per ascoltare sulla rete, gestire connessioni HTTP e servire velocemente **file statici**.
- **Applicazione web** (quello che scriveremo con Python e Flask): è il programma che contiene la **logica** dell'app (leggere i task, salvare un nuovo task, decidere cosa mostrare) e genera le risposte dinamiche.

---

### 10. Esperimento senza framework: un mini server con `http.server`

Prima di usare Flask, costruiamo un server web funzionante usando **solo la libreria standard di Python** (`http.server`). Questo serve a demistificare il funzionamento di un server: non c'è nessuna magia, è solo codice Python che riceve una richiesta e scrive testo su una connessione.

![flusso metodo get](./assets/flusso_metodo_get.png)

```python
# Importa le classi necessarie dal modulo http.server della libreria standard
from http.server import BaseHTTPRequestHandler, HTTPServer


# Definisce un gestore personalizzato ereditando da BaseHTTPRequestHandler
class MioHandler(BaseHTTPRequestHandler):
    # Questo metodo viene eseguito ogni volta che arriva una richiesta GET
    def do_GET(self):
        # 1. Scrive la status line: HTTP/1.0 200 OK
        self.send_response(200)
        # 2. Aggiunge l'header Content-Type
        self.send_header("Content-Type", "text/html; charset=utf-8")
        # 3. Termina gli header (inserisce la riga vuota obbligatoria)
        self.end_headers()
        # 4. Scrive il body HTML convertito in byte (UTF-8)
        self.wfile.write("<h1>Funziona tutto</h1>".encode("utf-8"))


# Avvia il server in ascolto su 127.0.0.1 porta 8000
if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), MioHandler)
    print("Server avviato su http://127.0.0.1:8000 (CTRL+C per uscire)")
    server.serve_forever()
```

Salva questo codice in un file `mini_server.py`, eseguilo con `python mini_server.py` e visita `http://127.0.0.1:8000` nel browser (oppure usa `curl -i http://127.0.0.1:8000/`).

### Domanda 3
Nel codice di `MioHandler`, cosa succede se dimentichiamo di chiamare `self.end_headers()` prima di `self.wfile.write(...)`?

[Vai alla risposta](risposte.md#risposta-3)

---

### 11. Approfondimento opzionale: lo stesso server con `socket`

> **Blocco opzionale**: questo paragrafo mostra cosa c'è *ancora più sotto* a `http.server`. Può essere saltato senza problemi se la classe vuole passare subito al capitolo successivo.

Un server HTTP, al livello più basso, usa i **socket** di rete: canali di comunicazione grezzi che inviano e ricevono byte. Il ciclo di vita è sempre: `bind` → `listen` → `accept` → `recv` → `send` → `close`.

![server socket](./assets/server_socket.png)

```python
# Importa il modulo socket per la comunicazione di rete a basso livello
import socket

# Crea un socket TCP/IP (AF_INET = IPv4, SOCK_STREAM = TCP)
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# Permette di riutilizzare subito la porta dopo la chiusura
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

# 1. bind: associa il socket all'indirizzo 127.0.0.1 e alla porta 8000
server_socket.bind(("127.0.0.1", 8000))
# 2. listen: mette il socket in ascolto di connessioni in entrata
server_socket.listen(1)
print("Server socket in ascolto su http://127.0.0.1:8000")

try:
    while True:
        # 3. accept: blocca l'esecuzione finché un client non si connette
        client_conn, client_addr = server_socket.accept()
        # 4. recv: legge fino a 1024 byte della richiesta HTTP grezza
        richiesta = client_conn.recv(1024).decode("utf-8", errors="replace")
        print("Richiesta ricevuta:\n", richiesta.splitlines()[0] if richiesta else "")

        # Prepara una risposta HTTP/1.1 completa come stringa (con \r\n)
        risposta = (
            "HTTP/1.1 200 OK\r\n"
            "Content-Type: text/html; charset=utf-8\r\n"
            "Connection: close\r\n"
            "\r\n"
            "<h1>Funziona tutto</h1>"
        )
        # 5. send: invia i byte della risposta al client
        client_conn.sendall(risposta.encode("utf-8"))
        # 6. close: chiude la connessione con questo client
        client_conn.close()
except KeyboardInterrupt:
    # Chiude il socket principale alla pressione di CTRL+C
    server_socket.close()
```

---

## Riepilogo

1. Il web si basa sul modello **client/server**: il client (browser) invia una richiesta, il server risponde.
2. Per raggiungere un server servono **IP** (tradotto da un hostname tramite **DNS**) e **porta** (`localhost` / `127.0.0.1` indicano la propria macchina).
3. Un **URL** è composto da schema, host, porta, path, query string e fragment (quest'ultimo non viene mai inviato al server).
4. **HTTP** è un protocollo testuale **request/response** e **stateless** (il server non ha memoria tra richieste diverse).
5. I **metodi HTTP** (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`) indicano l'azione desiderata; `GET`, `PUT` e `DELETE` sono idempotenti.
6. Gli **status code** (`2xx`, `3xx`, `4xx`, `5xx`) comunicano l'esito della richiesta; gli **header** (come `Content-Type`) descrivono il **body**.
7. Un **web server** serve file statici; un'**applicazione web** genera risposte dinamiche al momento.

### Domanda 4
Qual è la differenza tra un errore `404` e un errore `500`? Chi ha "colpa" nei due casi?

[Vai alla risposta](risposte.md#risposta-4)

---

## Errori comuni

### 1. Confondere "server" (macchina) con "server" (processo in ascolto)
- **Sintomo**: "Ho acceso il computer, perché `http://localhost:8000` dà connessione rifiutata?"
- **Causa**: Si pensa che il computer stesso sia il server, dimenticando che serve un **programma** in esecuzione e in ascolto su quella porta.
- **Correzione**: Avviare il processo server (es. `python mini_server.py`) e verificare che sia in ascolto sulla porta corretta.
- **Come riconoscerlo in futuro**: Errore `Connection refused` nel browser o in `curl`.

### 2. Pensare che il browser "esegua" il Python
- **Sintomo**: Ci si aspetta di vedere codice Python nel "Visualizza sorgente pagina" del browser.
- **Causa**: Confusione tra ciò che gira sul server (Python) e ciò che arriva al client (HTML/CSS/JS).
- **Correzione**: Ricordare che Python gira sul server, genera una stringa HTML e invia **solo** l'HTML al browser.
- **Come riconoscerlo in futuro**: Se nel browser appare codice Python grezzo come testo, significa che il server sta servendo il file `.py` come file statico invece di eseguirlo.

### 3. Ignorare che HTTP è stateless
- **Sintomo**: Si salva una variabile locale dentro `do_GET` pensando che il valore rimanga per l'utente successivo o per la richiesta successiva.
- **Causa**: Si applica la logica di un programma desktop continuo a un protocollo senza stato.
- **Correzione**: Ogni richiesta è a sé stante; per ricordare dati tra richieste servono meccanismi dedicati (cookie/sessioni o database, che vedremo nei prossimi capitoli).
- **Come riconoscerlo in futuro**: Dati che "spariscono" tra un click e l'altro.

---

## Per approfondire

- [MDN Web Docs — Panoramica su HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview)
- [MDN Web Docs — Cos'è un URL](https://developer.mozilla.org/en-US/docs/Learn/Common_questions/Web_mechanics/What_is_a_URL)
- [MDN Web Docs — Metodi di richiesta HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Methods)
- [MDN Web Docs — Codici di stato HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status)
- [Documentazione ufficiale Python — `http.server`](https://docs.python.org/3/library/http.server.html)
- [Documentazione ufficiale Python — `urllib.parse`](https://docs.python.org/3/library/urllib.parse.html)
- [Documentazione ufficiale Python — `socket`](https://docs.python.org/3/library/socket.html)

---

## Cosa fare ora?

- **Esercizi del capitolo**: [esercizi](esercizi.md)
- **Capitolo successivo**: [Setup e introduzione al framework Flask](../2_setup_flask/teoria.md)
