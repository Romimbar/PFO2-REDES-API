from flask import Flask, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import base64
from functools import wraps

app = Flask(__name__)
DATABASE = "tareas.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        # Crear tabla usuarios
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
            """
        )
        # Crear tabla tareas
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tareas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER NOT NULL,
                titulo TEXT NOT NULL,
                FOREIGN KEY(usuario_id) REFERENCES usuarios(id)
            )
            """
        )
        conn.commit()


def require_basic_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.headers.get("Authorization")
        if not auth or not auth.startswith("Basic "):
            return jsonify({"error": "Faltan credenciales"}), 401

        auth_decoded = base64.b64decode(auth.split(" ")[1]).decode("utf-8")
        usuario, password = auth_decoded.split(":")

        with get_db() as conn:
            user = conn.execute(
                "SELECT * FROM usuarios WHERE usuario = ?", (usuario,)
            ).fetchone()

        if (not user or
                not check_password_hash(user["password_hash"], password)):
            return jsonify({"error": "Credenciales inválidas"}), 401

        return f(usuario, *args, **kwargs)
    return decorated


@app.route("/registro", methods=["POST"])
def registro():
    data = request.get_json()
    usuario = data.get("usuario")
    contraseña = data.get("contraseña")

    if not usuario or not contraseña:
        return jsonify({"error": "Faltan datos"}), 400

    password_hash = generate_password_hash(contraseña)

    try:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO usuarios (usuario, password_hash) VALUES (?, ?)",
                (usuario, password_hash),
            )
            conn.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "Usuario ya existe"}), 400

    return jsonify({"mensaje": "Usuario registrado con éxito"}), 201


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    usuario = data.get("usuario")
    contraseña = data.get("contraseña")

    if not usuario or not contraseña:
        return jsonify({"error": "Faltan datos"}), 400

    with get_db() as conn:
        user = conn.execute(
            "SELECT * FROM usuarios WHERE usuario = ?", (usuario,)
        ).fetchone()

    if (not user or
            not check_password_hash(user["password_hash"], contraseña)):
        return jsonify({"error": "Credenciales inválidas"}), 401

    return jsonify({"mensaje": f"Bienvenido {usuario}"}), 200


@app.route("/tareas", methods=["GET", "POST"])
@require_basic_auth
def tareas(usuario):
    with get_db() as conn:
        # Obtener id del usuario
        user_row = conn.execute(
            "SELECT id FROM usuarios WHERE usuario = ?", (usuario,)
        ).fetchone()
        user_id = user_row["id"]

        if request.method == "POST":
            data = request.get_json()
            titulo = data.get("titulo")
            if titulo:
                conn.execute(
                    "INSERT INTO tareas (usuario_id, titulo) VALUES (?, ?)",
                    (user_id, titulo)
                )
                conn.commit()
                return jsonify({"mensaje": f"Tarea '{titulo}' creada"}), 201

        # GET: listar tareas
        tareas = conn.execute(
            "SELECT titulo FROM tareas WHERE usuario_id = ?", (user_id,)
        ).fetchall()

        tareas_html = "<ul>"
        for t in tareas:
            tareas_html += f"<li>{t['titulo']}</li>"
        tareas_html += "</ul>"

        return f"""
        <html>
            <head><title>Gestión de Tareas</title></head>
            <body>
                <h1>Bienvenido al Sistema de Tareas, {usuario}</h1>
                <p>Aquí están tus tareas:</p>
                {tareas_html}
            </body>
        </html>
        """


if __name__ == "__main__":
    init_db()
    print("Base de datos inicializada y servidor en ejecución...")
    app.run(debug=True)
