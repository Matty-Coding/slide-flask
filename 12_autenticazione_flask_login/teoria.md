# Capitolo 12 — Autenticazione con Flask-Login

## 1. Cosa fa Flask-Login (e cosa no)

**Flask-Login** gestisce la **sessione dell'utente autenticato** in Flask:
- Ricorda l'ID dell'utente loggato nei cookie di sessione (richiede `SECRET_KEY`).
- Mette a disposizione `current_user` in tutte le view e nei template Jinja2.
- Protegge le route con il decoratore `@login_required`.

**Cosa NON fa**: non gestisce il database né la cifratura delle password. Per l'hashing sicuro delle password si usa `werkzeug.security` (già installato con Flask).

---

## 2. Installazione e configurazione

```bash
pip install flask-login
```

| File | Ruolo | Codice essenziale |
|---|---|---|
| `app/extensions.py` | Istanzia `LoginManager` | `login_manager = LoginManager()` |
| `app/__init__.py` | Collega e imposta la view di login | `login_manager.init_app(app)` <br> `login_manager.login_view = "auth.login"` |
| `app/models/utente.py` | Carica l'utente dall'ID in sessione | `@login_manager.user_loader` |

---

## 3. Modello `Utente` (`UserMixin` + password hash)

Il modello eredita da `UserMixin` (che fornisce `is_authenticated`, `is_active`, `get_id()`) e `db.Model`.

```python
# File: app/models/utente.py
from flask_login import UserMixin
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db, login_manager


class Utente(UserMixin, db.Model):
    __tablename__ = "utenti"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


@login_manager.user_loader
def load_user(user_id: str) -> Utente | None:
    return db.session.get(Utente, int(user_id))
```

---

## 4. Login, Logout e Route protette

| Operazione | Codice essenziale | Effetto |
|---|---|---|
| **Login** | `login_user(utente, remember=True)` | Salva l'utente in sessione |
| **Logout** | `logout_user()` | Rimuove l'utente dalla sessione |
| **Proteggi route** | `@login_required` | Reindirizza a `login_view` se l'utente non è autenticato |
| **Utente corrente** | `current_user.username` <br> `current_user.is_authenticated` | Accessibile nelle view Python e nei template `{{ current_user }}` |

```python
# File: app/blueprints/auth.py
from flask import Blueprint, redirect, url_for
from flask_login import login_user, logout_user, login_required, current_user

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/profilo")
@login_required
def profilo():
    return f"Ciao, {current_user.username}!"


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.index"))
```

---

## 5. Link di riferimento ufficiali

- [Flask-Login — Documentazione ufficiale](https://flask-login.readthedocs.io/en/latest/)
- [Werkzeug — Password Hashing (`generate_password_hash`, `check_password_hash`)](https://werkzeug.palletsprojects.com/en/stable/utils/#module-werkzeug.security)
