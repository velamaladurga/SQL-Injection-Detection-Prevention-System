from flask import Flask, render_template, request, redirect, session, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db_connection
from detector import detect_sqli

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html")

# ---------------- LOG ATTACK ----------------
def log_attack(ip, endpoint, payload, attack_type, severity):
    conn = get_db_connection()
    conn.execute("""
        INSERT INTO attack_logs (ip_address, endpoint, payload, attack_type, severity)
        VALUES (?, ?, ?, ?, ?)
    """, (ip, endpoint, payload, attack_type, severity))
    conn.commit()
    conn.close()

# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()
        email = request.form["email"].strip()

        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        try:
            conn.execute(
                "INSERT INTO users (username, password_hash, email) VALUES (?, ?, ?)",
                (username, hashed_password, email)
            )
            conn.commit()
        except Exception as e:
            conn.close()
            return f"Error: {e}"

        conn.close()
        return redirect(url_for("secure_login"))

    return render_template("register.html")

# ---------------- SECURE LOGIN ----------------
@app.route("/secure_login", methods=["GET", "POST"])
def secure_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        ip = request.remote_addr

        combined_input = username + " " + password
        result = detect_sqli(combined_input)

        if result["is_attack"]:
            attack_type = result["findings"][0]["attack_type"]
            severity = result["findings"][0]["severity"]
            log_attack(ip, "/secure_login", combined_input, attack_type, severity)
            return render_template("secure_login.html", message="⚠ SQL Injection attempt detected and blocked!")

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["user"] = username
            return render_template("secure_login.html", message="✅ Login successful!")
        else:
            return render_template("secure_login.html", message="❌ Invalid credentials")

    return render_template("secure_login.html")

# ---------------- VULNERABLE LOGIN ----------------
@app.route("/vulnerable_login", methods=["GET", "POST"])
def vulnerable_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()

        # INTENTIONALLY VULNERABLE (FOR EDUCATIONAL DEMO ONLY)
        query = f"SELECT * FROM users WHERE username = '{username}' AND password_hash = '{password}'"
        print("Executing Query:", query)

        try:
            user = conn.execute(query).fetchone()
            conn.close()

            if user:
                return render_template("vulnerable_login.html", message="🔥 Login bypassed (vulnerable system)!")
            else:
                return render_template("vulnerable_login.html", message="❌ Login failed")
        except Exception as e:
            return render_template("vulnerable_login.html", message=f"Database Error: {e}")

    return render_template("vulnerable_login.html")

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    conn = get_db_connection()
    logs = conn.execute("SELECT * FROM attack_logs ORDER BY timestamp DESC").fetchall()
    conn.close()
    return render_template("dashboard.html", logs=logs)

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)