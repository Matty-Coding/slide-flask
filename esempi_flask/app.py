from flask import (
    Flask,
    render_template,
    request,
    abort,
    redirect,
    url_for,
    # jsonify,
    # make_response,
    # Response
)
import sqlite3
from pathlib import Path
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


app = Flask(__name__)

BASE_DIR = Path(__file__).parent.resolve()


def get_db():
    # instance
    connection = sqlite3.connect(BASE_DIR / "database.db")
    cursor = connection.cursor()

    return connection, cursor


def crea_tabella(connection: sqlite3.Connection, cursor: sqlite3.Cursor):
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            hash_password TEXT NOT NULL
        )
        """
    )

    connection.commit()
    connection.close()


class RegisterPayload:
    """classe di sola tipizzazione"""

    def __init__(self, username, email, hash_password):
        self.username = username
        self.email = email
        self.hash_password = hash_password


def inserisci_utente(
    connection: sqlite3.Connection,
    cursor: sqlite3.Cursor,
    payload: RegisterPayload
):
    # query parametrizzata per sql injection
    cursor.execute(
        """
        INSERT INTO users (username, email, hash_password) VALUES (?, ?, ?)
        """,
        (payload.username, payload.email, payload.hash_password)
    )

    connection.commit()
    connection.close()


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        # estrarre i dati dalla request
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")

        # validazione e normalizzazione
        username = username.strip()
        if not username:
            abort(400)

        email = email.strip()
        if not email:
            abort(400)

        # controlliamo (es. lunghezza minima, presenza di maiuscola, minuscola, numero, simbolo)
        if not password:
            abort(400)

        user_data = RegisterPayload(
            username,
            email,
            generate_password_hash(password)
        )

        # collegamento al db
        connection, cursor = get_db()

        # richiamo query di inserimento dopo la validazione e normalizzazione degli input
        inserisci_utente(connection, cursor, user_data)

        return redirect(url_for("login"))

    # metodo get => mostro il form vuoto da compilare
    return render_template("index.html")


@app.route("/login")
def login():
    return "pagina di login"


@app.route("/prova")
def prova():
    lista = [
        {"nome": "mario", "cognome": "rossi", "anni": 20},
        {"nome": "luca", "cognome": "rossi", "anni": 18},
        {"nome": "franco", "cognome": "rossi", "anni": 22},
        {"nome": "gianni", "cognome": "rossi", "anni": 25},
        {"nome": "pino", "cognome": "rossi", "anni": 23},
    ]

    return render_template("prova.html", lista_utenti=lista)
    # return jsonify(lista)
    # response: Response = make_response(jsonify(lista))
    # response.headers["Access-Control-Allow-Origin"] = "*"
    # return response


if __name__ == "__main__":
    connection, cursor = get_db()
    crea_tabella(connection, cursor)
    app.run(debug=True)
