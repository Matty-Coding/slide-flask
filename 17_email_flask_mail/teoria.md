# Capitolo 17 — Invio email con Flask-Mail

## 1. A cosa serve Flask-Mail

**Flask-Mail** è l'estensione ufficiale per inviare email direttamente da un'app Flask tramite protocollo **SMTP** (es. email di benvenuto, conferma account, reset password o notifiche).

---

## 2. Installazione e configurazione (`init_app`)

```bash
pip install Flask-Mail
```

| File | Ruolo | Codice essenziale |
|---|---|---|
| `.env` | Credenziali SMTP (mai su Git) | `MAIL_USERNAME=...` <br> `MAIL_PASSWORD=...` |
| `config.py` | Imposta i parametri SMTP | `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USE_TLS`, ecc. |
| `app/extensions.py` | Istanzia `Mail` | `mail = Mail()` |
| `app/__init__.py` | Collega `mail` nella factory | `mail.init_app(app)` |

```python
# File: config.py — variabili principali per SMTP
import os


class Config:
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER", "noreply@todolist.local")
```

---

## 3. Inviare un'email (`Message` e `mail.send`)

```python
from flask import Blueprint, render_template
from flask_mail import Message
from app.extensions import mail

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/invia-benvenuto")
def invia_benvenuto():
    msg = Message(
        subject="Benvenuto nella Todo List!",
        recipients=["mario@example.com"],
        body="Ciao Mario, il tuo account è attivo.",
        html=render_template("email/benvenuto.html", nome="Mario"),
    )
    mail.send(msg)
    return "Email inviata!"
```

> **Regola pratica**: in sviluppo locale o nei test automatici, imposta `MAIL_SUPPRESS_SEND = True` in `TestingConfig` (oppure usa un server SMTP finto come Mailtrap/Mailpit) per evitare di inviare email reali.

---

## 4. Link di riferimento ufficiali

- [Flask-Mail — Documentazione ufficiale](https://flask-mail.readthedocs.io/en/latest/)
