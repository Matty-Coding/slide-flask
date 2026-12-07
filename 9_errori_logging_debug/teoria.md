# Capitolo 9 — Gestione errori, Logging e Debug

## 1. Errori HTTP e `@app.errorhandler`

In Flask gli errori HTTP si gestiscono in due modi complementari:
- **`abort(codice)`**: interrompe subito la view e genera una risposta di errore (es. `404 Not Found`, `403 Forbidden`).
- **`@app.errorhandler(codice)`**: intercetta l'errore e restituisce una pagina HTML personalizzata (ricorda di restituire anche il codice di stato nella tupla!).

```python
# File: app/__init__.py (o app/errors.py registrato nella factory)
from flask import render_template


def register_error_handlers(app):
    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template("errors/500.html"), 500
```

---

## 2. Logging (`app.logger`)

Flask espone `app.logger`, un'istanza del modulo standard **`logging`** di Python. Sostituisce `print()` perché permette di filtrare per gravità, aggiungere timestamp e scrivere su file.

| Livello | Metodo | Quando usarlo |
|---|---|---|
| `DEBUG` | `app.logger.debug(...)` | Dettagli tecnici utili solo in sviluppo |
| `INFO` | `app.logger.info(...)` | Eventi normali (es. avvio app, login riuscito) |
| `WARNING` | `app.logger.warning(...)` | Situazioni anomale non bloccanti |
| `ERROR` | `app.logger.error(...)` | Errori gestiti o eccezioni |
| `CRITICAL` | `app.logger.critical(...)` | Errori gravi che compromettono l'app |

### Salvare i log su file (`RotatingFileHandler`)

```python
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    file_handler = RotatingFileHandler("app.log", maxBytes=10240, backupCount=3)
    file_handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]")
    )
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
```

---

## 3. Debug Mode (`DEBUG = True`)

Attivabile in `config.py` (`DEBUG = True`) o con `flask --app run run --debug`:
- **Reloader automatico**: riavvia il server a ogni salvataggio di un file `.py`.
- **Debugger interattivo (Werkzeug)**: mostra il traceback completo nel browser con console Python interattiva.

> **Pericolo**: non attivare **mai** `DEBUG = True` in produzione! Il debugger interattivo permette di eseguire codice arbitrario sul server.

---

## 4. Link di riferimento ufficiali

- [Flask — Application Errors e Error Handlers](https://flask.palletsprojects.com/en/stable/errorhandling/)
- [Flask — Logging](https://flask.palletsprojects.com/en/stable/logging/)
- [Flask — Debug Mode](https://flask.palletsprojects.com/en/stable/debugging/)
- [Python — Modulo standard `logging`](https://docs.python.org/3/library/logging.html)
