# Capitolo 10 — Struttura di un progetto Flask completo

Passare da un `app.py` monolitico a una struttura modulare permette di scalare il progetto, separare le responsabilità ed evitare import circolari.

---

## 1. Albero completo del progetto

```text
todolist/
├── app/
│   ├── __init__.py          # Application Factory: create_app()
│   ├── extensions.py        # Istanze delle estensioni (db, login_manager, csrf...)
│   ├── models/              # Modelli del database (es. task.py, user.py)
│   ├── blueprints/          # Route divise per dominio (es. main.py, tasks.py, auth.py)
│   ├── templates/           # Template HTML Jinja2 (organizzati per blueprint)
│   └── static/              # CSS, JS, immagini
├── config.py                # Classi di configurazione (Dev, Test, Prod)
├── run.py                   # Entry point per avviare l'app
├── .env                     # Variabili d'ambiente e segreti (NON committare)
├── .gitignore               # File e cartelle esclusi da Git
└── requirements.txt         # Dipendenze Python del progetto
```

---

## 2. Configurazione: `.env`, `.gitignore` e `config.py`

### `.env` (locale, mai su Git)
Contiene chiavi segrete, stringhe di connessione e impostazioni dipendenti dall'ambiente.

```ini
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=chiave-segreta-casuale-molto-lunga
DATABASE_URL=sqlite:///todolist.db
```

### `.gitignore`
Impedisce di pubblicare segreti, cache Python, ambienti virtuali e database locali.

```gitignore
# Ambienti virtuali
venv/
.venv/

# Segreti e configurazioni locali
.env

# Cache Python
__pycache__/
*.pyc

# Database locali / file di istanza
*.db
*.sqlite3
instance/
flask_session/
```

### `config.py`
Legge le variabili da `.env` (tramite `python-dotenv` o `os.environ`) e definisce profili separati.

```python
import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-key-non-sicura")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///app.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
```

---

## 3. Application Factory e Blueprint

### `app/__init__.py`
La funzione `create_app()` crea l'istanza Flask, carica la configurazione, inizializza le estensioni e registra i Blueprint.

```python
from flask import Flask
from config import DevelopmentConfig
from app.extensions import db, login_manager, csrf, sess


def create_app(config_class=DevelopmentConfig):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Collega le estensioni all'app (pattern init_app)
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    sess.init_app(app)

    # Registra i Blueprint
    from app.blueprints.main import main_bp
    from app.blueprints.tasks import tasks_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(tasks_bp, url_prefix="/tasks")

    return app
```

### `app/blueprints/tasks.py`
Ogni Blueprint raggruppa route, template e logica di una specifica area funzionale.

```python
from flask import Blueprint, render_template

tasks_bp = Blueprint("tasks", __name__)


@tasks_bp.route("/")
def lista():
    return render_template("tasks/lista.html")
```

---

## 4. Estensioni fondamentali (`app/extensions.py`)

Per evitare **import circolari**, le estensioni si istanziano **senza `app`** in `extensions.py` e si collegano dentro `create_app()` con `.init_app(app)`.

```python
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_session import Session

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()
sess = Session()
```

### Cosa comportano e dove si approfondiscono

| Estensione | Cosa fa | Cosa comporta nel progetto | Approfondimento |
|---|---|---|---|
| **Flask-SQLAlchemy** | ORM per gestire il database con classi Python | Richiede `SQLALCHEMY_DATABASE_URI` in `config.py` e la cartella `models/` | Database e modelli |
| **Flask-WTF** | Gestione form, validazione e protezione **CSRF** | Richiede `SECRET_KEY`; aggiunge `csrf_token` automatico alle form `POST` | Form avanzati e CSRF (`csrf.md`) |
| **Flask-Login** | Gestione autenticazione, `current_user` e `@login_required` | Richiede `SECRET_KEY`, un modello `User` e `login_manager.login_view` | Autenticazione utenti |
| **Flask-Session** | Salva le sessioni lato server (filesystem/Redis) invece che nei cookie | Crea la cartella `flask_session/` (da mettere in `.gitignore`) e supera il limite di 4 KB dei cookie | Sessioni server-side |

---

## 5. Entry point (`run.py`)

```python
from dotenv import load_dotenv
from app import create_app

load_dotenv()  # Carica le variabili dal file .env
app = create_app()

if __name__ == "__main__":
    app.run()
```

## [Sicurezza riepilogativa](https://flask.palletsprojects.com/en/stable/web-security/)