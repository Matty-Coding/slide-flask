# Capitolo 16 — Protezione DoS e Rate Limiting con Flask-Limiter

## 1. Cos'è un attacco DoS e cos'è il Rate Limiting

Un attacco **DoS** (*Denial of Service*) mira a rendere un'applicazione inutilizzabile saturando le risorse del server con migliaia di richieste in pochi secondi (oppure tentando attacchi *brute-force* su `/login`).

Il **Rate Limiting** limita quante richieste un singolo client (identificato di solito tramite indirizzo IP) può effettuare in un certo intervallo di tempo. Superato il limite, il server risponde con **`429 Too Many Requests`**.

---

## 2. Installazione e configurazione (`init_app`)

```bash
pip install Flask-Limiter
```

| File | Ruolo | Codice essenziale |
|---|---|---|
| `app/extensions.py` | Istanzia `Limiter` | `limiter = Limiter(key_func=get_remote_address, default_limits=["200 per day", "50 per hour"])` |
| `app/__init__.py` | Collega `limiter` nella factory | `limiter.init_app(app)` |

```python
# File: app/extensions.py
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://",  # In produzione usa Redis: "redis://localhost:6379"
)
```

---

## 3. Limiti per singola route (`@limiter.limit`)

Oltre ai limiti globali, puoi applicare regole più restrittive sugli endpoint sensibili (es. login, registrazione, invio form):

```python
from flask import Blueprint
from app.extensions import limiter

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():
    return "Tentativo di login"


@auth_bp.route("/health")
@limiter.exempt  # Esclude questa route dal rate limiting
def health():
    return "OK"
```

---

## 4. Storage backend (`storage_uri`)

| Valore `storage_uri` | Dove salva i contatori | Quando usarlo |
|---|---|---|
| `"memory://"` | RAM del singolo processo | Sviluppo locale |
| `"redis://localhost:6379"` | Server Redis condiviso | Produzione con più worker (es. Gunicorn) |

---

## 5. Link di riferimento ufficiali

- [Flask-Limiter — Documentazione ufficiale](https://flask-limiter.readthedocs.io/en/stable/)
- [MDN — HTTP `429 Too Many Requests`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/429)
