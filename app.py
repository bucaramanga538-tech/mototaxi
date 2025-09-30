from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "supersecretkey"


# ===================== BASE DE DATOS =====================
def init_db():
    conn = sqlite3.connect("torito.db")
    cursor = conn.cursor()

    # Tabla de usuarios
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    # Tabla de viajes
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS viajes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        origen TEXT NOT NULL,
        destino TEXT NOT NULL,
        precio REAL NOT NULL
    )
    """)

    conn.commit()
    conn.close()


init_db()


# ===================== RUTAS PRINCIPALES =====================
@app.route("/")
def index():
    conn = sqlite3.connect("torito.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM viajes ORDER BY id DESC")
    viajes = cursor.fetchall()
    conn.close()
    return render_template("index.html", viajes=viajes)


@app.route("/solicitar", methods=["GET", "POST"])
def solicitar():
    if request.method == "POST":
        origen = request.form["origen"]
        destino = request.form["destino"]
        precio = request.form["precio"]

        conn = sqlite3.connect("torito.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO viajes (origen, destino, precio) VALUES (?, ?, ?)",
            (origen, destino, precio),
        )
        conn.commit()
        conn.close()

        flash("✅ Viaje publicado correctamente.", "success")
        return redirect(url_for("index"))

    return render_template("solicitar.html")


@app.route("/historial")
def historial():
    conn = sqlite3.connect("torito.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM viajes")
    viajes = cursor.fetchall()
    conn.close()
    return render_template("historial.html", viajes=viajes)


# ===================== LOGIN Y REGISTRO =====================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("torito.db")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM usuarios WHERE email = ? AND password = ?",
            (email, password),
        )
        user = cursor.fetchone()
        conn.close()

        if user:
            session["usuario"] = user[1]  # guarda el nombre
            flash(f"👋 Bienvenido {user[1]}", "success")
            return redirect(url_for("index"))
        else:
            flash("❌ Credenciales incorrectas", "danger")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        nombre = request.form["nombre"]
        email = request.form["email"]
        password = request.form["password"]

        try:
            conn = sqlite3.connect("torito.db")
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO usuarios (nombre, email, password) VALUES (?, ?, ?)",
                (nombre, email, password),
            )
            conn.commit()
            conn.close()

            flash("✅ Registro exitoso. Ahora inicia sesión.", "success")
            return redirect(url_for("login"))
        except:
            flash("⚠️ El correo ya está registrado.", "warning")

    return render_template("register.html")


@app.route("/logout")
def logout():
    session.pop("usuario", None)
    flash("👋 Sesión cerrada.", "info")
    return redirect(url_for("login"))


# ===================== MAIN =====================
if __name__ == "__main__":
    app.run(debug=True)
