# Capitolo 11 — Database con SQLAlchemy e Flask-SQLAlchemy

## 1. SQLAlchemy vs Flask-SQLAlchemy

**SQLAlchemy** è un pacchetto Python **autonomo e indipendente da Flask**: è l'ORM (*Object-Relational Mapping*) più diffuso in Python e può essere usato in qualsiasi script, CLI o altro framework web.

**Flask-SQLAlchemy** non sostituisce SQLAlchemy, ma è una **semplice integrazione facilitata** per Flask che:
- Gestisce automaticamente il ciclo di vita della sessione (`db.session`) legandolo al contesto della richiesta HTTP.
- Si integra con `app.config` (`SQLALCHEMY_DATABASE_URI`) e con il pattern `init_app()`.
- Offre helper comodi per Flask come `db.get_or_404()`.

---

## 2. Configurazione e `init_app`

```bash
pip install flask-sqlalchemy
```

| File | Ruolo | Codice essenziale |
|---|---|---|
| `config.py` | Definisce l'URI del database | `SQLALCHEMY_DATABASE_URI = "sqlite:///todolist.db"` |
| `app/extensions.py` | Istanzia `db` senza `app` | `db = SQLAlchemy()` |
| `app/__init__.py` | Collega `db` nella factory | `db.init_app(app)` |

---

## 3. Modelli moderni e tipizzati (`Mapped` e `mapped_column`)

Con SQLAlchemy 2.0 i modelli si definiscono usando le annotazioni di tipo Python (`Mapped[...]`) e `mapped_column(...)`. Questo garantisce controllo dei tipi nell'editor e codice più leggibile.

```python
# File: app/models/utente.py
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.extensions import db


class Utente(db.Model):
    __tablename__ = "utenti"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)

    # Relazione 1-N: un Utente ha molti Task
    tasks: Mapped[list["Task"]] = relationship(
        back_populates="autore",
        cascade="all, delete-orphan",
    )
```

---

## 4. Relazioni (`ForeignKey` e `relationship`)

### Relazione 1-N (Uno-a-Molti)
La chiave esterna (`ForeignKey`) va sempre sul lato **"molti"** (`Task`). `relationship` con `back_populates` collega i due modelli in modo bidirezionale in Python.

```python
# File: app/models/task.py
from typing import Optional
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.extensions import db


class Task(db.Model):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    titolo: Mapped[str] = mapped_column(String(100), nullable=False)
    completato: Mapped[bool] = mapped_column(default=False)
    note: Mapped[Optional[str]] = mapped_column(String(255))  # Nullable (opzionale)

    # Chiave esterna verso utenti.id
    utente_id: Mapped[int] = mapped_column(ForeignKey("utenti.id"), nullable=False)

    # Lato "uno" della relazione
    autore: Mapped["Utente"] = relationship(back_populates="tasks")
```

### Relazione N-N (Molti-a-Molti)
Richiede una **tabella ponte** (`db.Table`) che contiene le due `ForeignKey` e viene passata al parametro `secondary` di `relationship()`.

```python
task_tag = db.Table(
    "task_tag",
    db.Column("task_id", ForeignKey("tasks.id"), primary_key=True),
    db.Column("tag_id", ForeignKey("tags.id"), primary_key=True),
)
```

---

## 5. Operazioni CRUD essenziali (sintassi 2.0)

| Operazione | Codice | Note |
|---|---|---|
| **Crea tabelle** | `db.create_all()` | Da eseguire dentro `with app.app_context():` |
| **Create (`INSERT`)** | `db.session.add(task)` <br> `db.session.commit()` | `commit()` salva su disco; in caso di errore `db.session.rollback()` |
| **Read tutti (`SELECT`)** | `db.session.scalars(db.select(Task)).all()` | Sintassi moderna `db.select(...)` |
| **Read filtrato (`WHERE`)** | `db.session.scalars(db.select(Task).where(Task.completato == False)).all()` | `where(...)` sostituisce il vecchio `.filter_by()` |
| **Read singolo per ID** | `db.get_or_404(Task, task_id)` | Restituisce `404` automatico se l'ID non esiste |
| **Update (`UPDATE`)** | `task.completato = True` <br> `db.session.commit()` | Modifica l'attributo e fai `commit()` |
| **Delete (`DELETE`)** | `db.session.delete(task)` <br> `db.session.commit()` | Rimuove la riga dal database |

---

## 6. Link di riferimento ufficiali

- [Flask-SQLAlchemy — Documentazione ufficiale](https://flask-sqlalchemy.palletsprojects.com/en/stable/)
- [Flask-SQLAlchemy — Quickstart e configurazione](https://flask-sqlalchemy.palletsprojects.com/en/stable/quickstart/)
- [Flask-SQLAlchemy — Definire i modelli (`Mapped`, `mapped_column`)](https://flask-sqlalchemy.palletsprojects.com/en/stable/models/)
- [SQLAlchemy 2.0 — Documentazione ufficiale (ORM)](https://docs.sqlalchemy.org/en/20/orm/)
- [SQLAlchemy 2.0 — Dichiarazione modelli con `Mapped` e `mapped_column`](https://docs.sqlalchemy.org/en/20/orm/mapping_styles.html#orm-declarative-mapping)
- [SQLAlchemy 2.0 — Relazioni (`relationship`, 1-N, N-N)](https://docs.sqlalchemy.org/en/20/orm/basic_relationships.html)
- [SQLAlchemy 2.0 — Query con `select()`](https://docs.sqlalchemy.org/en/20/orm/queryguide/select.html)
