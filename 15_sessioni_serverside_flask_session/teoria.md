# Capitolo 15 — Sessioni server-side con Flask-Session

## 1. Sessione standard di Flask vs Flask-Session

Di default Flask salva la `session` **dentro un cookie nel browser** (firmato con `SECRET_KEY`). Questo ha due limiti:
1. **Limite di dimensione (~4 KB)**: non puoi salvarci liste lunghe o oggetti grandi.
2. **Visibilità**: i dati sono firmati (non modificabili), ma **leggibili** in chiaro dal browser (sono solo codificati in Base64).

**Flask-Session** sposta i dati della sessione **sul server** (filesystem, Redis o database): nel cookie del browser viaggia solo un **ID di sessione casuale**.

---

## 2. Installazione e configurazione

```bash
pip install flask-session
```

| File | Ruolo | Codice essenziale |
|---|---|---|
| `config.py` | Sceglie dove salvare le sessioni | `SESSION_TYPE = "filesystem"` |
| `app/extensions.py` | Istanzia `Session` | `sess = Session()` |
| `app/__init__.py` | Collega `sess` nella factory | `sess.init_app(app)` |
| `.gitignore` | Esclude i file di sessione locali | `flask_session/` |

---

## 3. Backend principali (`SESSION_TYPE`)

| Valore `SESSION_TYPE` | Dove salva i dati | Quando usarlo |
|---|---|---|
| `"filesystem"` | Cartella locale `flask_session/` | Sviluppo o app su singolo server |
| `"redis"` | Server Redis in memoria | Produzione, app veloci e multi-worker |
| `"sqlalchemy"` | Tabella nel database SQLAlchemy | Produzione senza dover aggiungere Redis |

---

## 4. Utilizzo nelle view (non cambia nulla)

Il codice nelle view rimane **identico** alla `session` standard di Flask: cambia solo *dove* Flask salva i dati sotto il cofano.

```python
from flask import Blueprint, session

main_bp = Blueprint("main", __name__)


@main_bp.route("/salva-preferenza")
def salva_preferenza():
    session["filtri_attivi"] = ["lavoro", "urgente"]
    return "Preferenza salvata lato server!"


@main_bp.route("/leggi-preferenza")
def leggi_preferenza():
    filtri = session.get("filtri_attivi", [])
    return f"Filtri: {filtri}"
```

---

## 5. Link di riferimento ufficiali

- [Flask-Session — Documentazione ufficiale](https://flask-session.readthedocs.io/en/latest/)
- [Flask — Sessions (funzionamento base)](https://flask.palletsprojects.com/en/stable/quickstart/#sessions)
