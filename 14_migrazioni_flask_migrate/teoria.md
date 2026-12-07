# Capitolo 14 — Migrazioni del database con Alembic e Flask-Migrate

## 1. Alembic vs Flask-Migrate

**Alembic** è il pacchetto Python **autonomo** (sviluppato dal team di SQLAlchemy) per gestire le migrazioni dello schema del database.

**Flask-Migrate** è la **semplice integrazione facilitata** per Flask che collega Alembic a `Flask-SQLAlchemy` e aggiunge i comandi `flask db ...` al terminale.

### Perché non basta `db.create_all()`?
`db.create_all()` crea le tabelle solo se **non esistono ancora**. Se aggiungi o modifichi una colonna in un modello esistente, `db.create_all()` non fa nulla. Le **migrazioni** permettono di evolvere il database nel tempo senza perdere i dati salvati.

---

## 2. Installazione e configurazione

```bash
pip install flask-migrate
```

| File | Ruolo | Codice essenziale |
|---|---|---|
| `app/extensions.py` | Istanzia `Migrate` | `migrate = Migrate()` |
| `app/__init__.py` | Collega `migrate` a `app` e `db` | `migrate.init_app(app, db)` |

---

## 3. Flusso di lavoro (`flask db`)

### 1. Inizializzazione (una sola volta per progetto)
Crea la cartella `migrations/` che conterrà lo storico delle modifiche.

```bash
flask --app run db init
```

### 2. Generare una migrazione (ogni volta che modifichi i modelli)
Confronta i modelli Python con il database attuale e genera uno script Python nella cartella `migrations/versions/`.

```bash
flask --app run db migrate -m "Aggiunta colonna scadenza a Task"
```

### 3. Applicare la migrazione al database
Esegue effettivamente le modifiche (`ALTER TABLE`, `CREATE TABLE`, ecc.) sul database.

```bash
flask --app run db upgrade
```

### Comandi utili aggiuntivi

| Comando | Effetto |
|---|---|
| `flask --app run db downgrade` | Annulla l'ultima migrazione applicata |
| `flask --app run db current` | Mostra la versione attuale del database |
| `flask --app run db history` | Elenca tutte le migrazioni create |

> **Regola pratica**: controlla sempre il file generato in `migrations/versions/` prima di lanciare `upgrade`, e committa la cartella `migrations/` su Git insieme al codice.

---

## 4. Link di riferimento ufficiali

- [Flask-Migrate — Documentazione ufficiale](https://flask-migrate.readthedocs.io/en/latest/)
- [Alembic — Documentazione ufficiale](https://alembic.sqlalchemy.org/en/latest/)
