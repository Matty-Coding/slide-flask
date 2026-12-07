# Capitolo 10 — Struttura di un progetto Flask completo

Passare da un `app.py` monolitico a una struttura modulare permette di scalare il progetto, separare le responsabilità ed evitare import circolari.

---

## 1. Albero completo del progetto

```text
todolist/
├── app/
│   ├── __init__.py              # Application Factory: create_app()
│   ├── extensions.py            # Istanze delle estensioni (db, login_manager, csrf...)
│   ├── exceptions.py            # Eccezioni applicative personalizzate (es. TaskNotFoundError)
│   ├── models/                  # Modelli del database
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── task.py
│   ├── blueprints/              # Moduli funzionali separati (routes + services)
│   │   ├── users/
│   │   │   ├── __init__.py      # Definizione Blueprint users_bp
│   │   │   ├── routes.py        # Endpoint HTTP (/users/login, /users/profilo)
│   │   │   └── services.py      # Logica di business utenti (registrazione, ricerca)
│   │   └── tasks/
│   │       ├── __init__.py      # Definizione Blueprint tasks_bp
│   │       ├── routes.py        # Endpoint HTTP (/tasks/, /tasks/nuova)
│   │       └── services.py      # Logica di business task (creazione, completamento)
│   ├── templates/               # Template HTML Jinja2
│   │   ├── base.html
│   │   ├── users/
│   │   │   ├── login.html
│   │   │   └── profilo.html
│   │   ├── tasks/
│   │   │   ├── lista.html
│   │   │   └── nuova.html
│   │   └── errors/
│   │       └── 404.html
│   └── static/                  # Asset statici
│       ├── css/style.css
│       └── js/app.js
├── scripts/                     # Script standalone di manutenzione o popolamento
│   ├── seed_db.py               # Popola il DB con dati iniziali
│   └── cleanup_tasks.py         # Pulizia periodica task completati
├── data/                        # Dati locali, file JSON di import/export, DB SQLite
│   ├── init_tasks.json
│   └── todolist.db
├── config.py                    # Classi di configurazione (Dev, Test, Prod)
├── run.py                       # Entry point per avviare l'app
├── .env                         # Variabili d'ambiente e segreti (NON committare)
├── .gitignore                   # File e cartelle esclusi da Git
└── requirements.txt             # Dipendenze Python del progetto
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
    from app.blueprints.users import users_bp
    from app.blueprints.tasks import tasks_bp

    app.register_blueprint(users_bp, url_prefix="/users")
    app.register_blueprint(tasks_bp, url_prefix="/tasks")

    return app
```

### Eccezioni personalizzate (`app/exceptions.py`)
Separare gli errori di dominio permette ai `services.py` di lanciare eccezioni chiare che le route traducono in risposte HTTP.

```python
# File: app/exceptions.py
class AppError(Exception):
    """Eccezione base dell'applicazione."""


class TaskNotFoundError(AppError):
    """Sollevata quando un task richiesto non esiste."""


class EmailGiaRegistrataError(AppError):
    """Sollevata in registrazione se l'email è già presente."""
```

### Blueprint `tasks` (view pulite + service separato)
Le **route** si occupano solo di HTTP (`request`, `render_template`, `redirect`, `abort`); la logica di business e le query stanno in **`services.py`**.

```python
# File: app/blueprints/tasks/services.py
from app.extensions import db
from app.models.task import Task
from app.exceptions import TaskNotFoundError


def lista_task_utente(user_id: int) -> list[Task]:
    return db.session.scalars(db.select(Task).where(Task.user_id == user_id)).all()


def completa_task(task_id: int) -> Task:
    task = db.session.get(Task, task_id)
    if not task:
        raise TaskNotFoundError(f"Task {task_id} non trovato")
    task.completato = True
    db.session.commit()
    return task
```

```python
# File: app/blueprints/tasks/routes.py
from flask import render_template, redirect, url_for, abort
from flask_login import login_required, current_user
from app.blueprints.tasks import tasks_bp
from app.blueprints.tasks import services
from app.exceptions import TaskNotFoundError


@tasks_bp.route("/")
@login_required
def lista():
    tasks = services.lista_task_utente(current_user.id)
    return render_template("tasks/lista.html", tasks=tasks)


@tasks_bp.route("/<int:task_id>/completa", methods=["POST"])
@login_required
def completa(task_id: int):
    try:
        services.completa_task(task_id)
    except TaskNotFoundError:
        abort(404)
    return redirect(url_for("tasks.lista"))
```

### Blueprint `users` (struttura speculare)
```python
# File: app/blueprints/users/services.py
from app.extensions import db
from app.models.user import User
from app.exceptions import EmailGiaRegistrataError


def registra_utente(username: str, email: str, password: str) -> User:
    esiste = db.session.scalar(db.select(User).where(User.email == email))
    if esiste:
        raise EmailGiaRegistrataError("Email già in uso")
    utente = User(username=username, email=email)
    utente.set_password(password)
    db.session.add(utente)
    db.session.commit()
    return utente
```

```python
# File: app/blueprints/users/routes.py
from flask import render_template, request, redirect, url_for, flash
from app.blueprints.users import users_bp
from app.blueprints.users import services
from app.exceptions import EmailGiaRegistrataError


@users_bp.route("/registrazione", methods=["GET", "POST"])
def registrazione():
    if request.method == "POST":
        try:
            services.registra_utente(
                request.form["username"],
                request.form["email"],
                request.form["password"],
            )
            return redirect(url_for("users.login"))
        except EmailGiaRegistrataError as e:
            flash(str(e), "errore")
    return render_template("users/login.html")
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