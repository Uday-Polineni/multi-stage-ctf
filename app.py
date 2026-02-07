import os
import sqlite3
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    send_from_directory,
    g,
)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "ctf.db")
ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")

app = Flask(__name__)
# TODO: change this in production (e.g., use os.urandom(24))
app.config['SECRET_KEY'] = 'a3c8dfe99a02a1a5edb29d992c7af8b0e403d2bb5ad32fa82e99790f6621ef0d'
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = False   # enable True once HTTPS enabled
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = 3600

# ---------- DB SETUP (Stage 4) ----------

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Initialize the SQLite DB for the Stage 4 login."""
    if not os.path.exists(DB_PATH):
        db = sqlite3.connect(DB_PATH)
        cur = db.cursor()
        cur.execute(
            """
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                password TEXT NOT NULL
            );
            """
        )
        # Credentials that Stage 3 reveals
        cur.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            ("admin", "final_web_pwn3d"),
        )
        db.commit()
        db.close()


# Make sure DB exists when app starts (Flask dev or Gunicorn)
init_db()


# ---------- GENERAL ROUTES ----------

@app.route("/")
def index():
    # Home page does NOT show all stages.
    # Just intro + "Start Investigation" button.
    return render_template("index.html")


@app.route("/artifacts/<path:filename>")
def get_artifact(filename):
    return send_from_directory(ARTIFACTS_DIR, filename, as_attachment=True)


# ---------- STAGE 1: Network Evidence ----------

@app.route("/stage1", methods=["GET", "POST"])
def stage1():
    correct_key = "rot13iscoming!"

    if request.method == "POST":
        user_key = request.form.get("key", "").strip()

        if user_key == correct_key:
            session.permanent = True
            session["stage2_unlocked"] = True
            # Render a temporary success page
            return render_template("stage1_success.html")
        else:
            return render_template("stage1.html", message="Incorrect. Re-check the packet capture.")

    return render_template("stage1.html")



# ---------- STAGE 2: Cryptography ----------

@app.route("/stage2", methods=["GET", "POST"])
def stage2():
    # You must solve Stage 1 to get here
    if not session.get("stage2_unlocked"):
        return redirect(url_for("stage1"))

    encoded_blob = "H1EOE0HmK0gSJG1lMKMsoJIsZwNlAD=="
    correct_output = "STAGE3_KEY=rev_me_2025"

    message = None

    if request.method == "POST":
        user_out = request.form.get("output", "").strip()

        if user_out == correct_output:
            session.permanent = True
            session["stage3_unlocked"] = True
            return render_template("stage2_success.html")
        else:
            message = "Incorrect decryption result."

    return render_template(
        "stage2.html",
        encoded_blob=encoded_blob,
        message=message,
    )


# ---------- STAGE 4: Web Exploitation (Final Flag) ----------

@app.route("/stage3", methods=["GET", "POST"])
def stage3():
    if not session.get("stage3_unlocked"):
        return redirect(url_for("stage1"))

    error = None
    final_flag = None

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        db = get_db()

        # INTENTIONALLY VULNERABLE QUERY FOR CTF PURPOSES
        query = (
            f"SELECT * FROM users WHERE username = '{username}' "
            f"AND password = '{password}'"
        )

        try:
            cur = db.execute(query)
            row = cur.fetchone()
        except sqlite3.Error as e:
            error = f"SQL error: {e}"
            row = None

        if row:
            final_flag = "flag{multi_stage_ctf_master_2025}"
        else:
            if error is None:
                error = "Invalid credentials (or your injection failed)."

    # If final_flag is set, show success template; otherwise show login form
    if final_flag:
        return render_template("stage3_success.html", flag=final_flag)

    return render_template("stage3_login.html", error=error)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
