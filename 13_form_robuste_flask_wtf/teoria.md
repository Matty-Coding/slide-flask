# Capitolo 13 — Form robuste con WTForms e Flask-WTF

## 1. WTForms vs Flask-WTF

**WTForms** è un pacchetto Python **autonomo e indipendente da Flask** per definire form HTML come classi Python, validare i dati e generare i campi nei template.

**Flask-WTF** è l'integrazione facilitata per Flask che:
- Collega automaticamente i dati di `request.form` alla classe della form.
- Aggiunge la protezione **CSRF** (*Cross-Site Request Forgery*) automatica tramite `SECRET_KEY` (vedi [csrf.md](../7_form_e_metodi_http/csrf.md)).
- Offre il metodo `form.validate_on_submit()`, che verifica in un colpo solo se la richiesta è `POST` e se tutti i validatori sono superati.

---

## 2. Installazione e configurazione

```bash
pip install flask-wtf
```

| File | Ruolo | Codice essenziale |
|---|---|---|
| `config.py` | Chiave per firmare i token CSRF | `SECRET_KEY = os.environ.get("SECRET_KEY", "dev-key")` |
| `app/extensions.py` | Protezione CSRF globale (opzionale) | `csrf = CSRFProtect()` |
| `app/__init__.py` | Collega `csrf` nella factory | `csrf.init_app(app)` |

---

## 3. Definire una form (`app/forms.py`)

Ogni form eredita da `FlaskForm`. I campi si importano da `wtforms` e i validatori da `wtforms.validators`.

```python
# File: app/forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Length


class TaskForm(FlaskForm):
    titolo = StringField(
        "Titolo",
        validators=[DataRequired(message="Il titolo è obbligatorio"), Length(min=3, max=100)],
    )
    completato = BooleanField("Completato")
    submit = SubmitField("Salva task")
```

### Campi e validatori più comuni

| Tipo | Elementi principali |
|---|---|
| **Campi (`wtforms`)** | `StringField`, `TextAreaField`, `PasswordField`, `EmailField`, `IntegerField`, `BooleanField`, `SelectField`, `SubmitField` |
| **Validatori (`wtforms.validators`)** | `DataRequired()`, `Length(min=..., max=...)`, `Email()`, `EqualTo("password")`, `NumberRange(min=..., max=...)`, `Optional()` |

---

## 4. Usare la form nella view e nel template

### Nella view (`app/blueprints/tasks.py`)

```python
from flask import Blueprint, render_template, redirect, url_for
from app.forms import TaskForm

tasks_bp = Blueprint("tasks", __name__)


@tasks_bp.route("/nuova", methods=["GET", "POST"])
def nuova():
    form = TaskForm()
    if form.validate_on_submit():
        # Dati validati e pronti: form.titolo.data, form.completato.data
        return redirect(url_for("tasks.lista"))
    return render_template("tasks/nuova.html", form=form)
```

### Nel template (`templates/tasks/nuova.html`)

`{{ form.hidden_tag() }}` è obbligatorio: inserisce il campo nascosto con il **CSRF token**.

```html
<form method="POST">
    {{ form.hidden_tag() }}

    <div>
        {{ form.titolo.label }}
        {{ form.titolo() }}
        {% for errore in form.titolo.errors %}
            <span class="errore">{{ errore }}</span>
        {% endfor %}
    </div>

    <div>{{ form.completato() }} {{ form.completato.label }}</div>
    {{ form.submit() }}
</form>
```

---

## 5. Link di riferimento ufficiali

- [Flask-WTF — Documentazione ufficiale](https://flask-wtf.readthedocs.io/en/stable/)
- [Flask-WTF — Quickstart e `FlaskForm`](https://flask-wtf.readthedocs.io/en/stable/quickstart/)
- [Flask-WTF — Protezione CSRF](https://flask-wtf.readthedocs.io/en/stable/csrf/)
- [WTForms — Documentazione ufficiale](https://wtforms.readthedocs.io/en/stable/)
- [WTForms — Elenco campi (`fields`)](https://wtforms.readthedocs.io/en/stable/fields/)
- [WTForms — Elenco validatori (`validators`)](https://wtforms.readthedocs.io/en/stable/validators/)
