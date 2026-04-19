from flask import Flask, render_template, request, redirect, session, flash, url_for
import sqlite3
from datetime import timedelta
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "secret123"
app.permanent_session_lifetime = timedelta(days=7)

# ----- Admin credentials -----
# Password is hashed for security
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD_HASH = generate_password_hash("1234")

# ----- Initialize Database -----
def init_db():
    with sqlite3.connect("database.db") as conn:
        c = conn.cursor()
        c.execute("""CREATE TABLE IF NOT EXISTS members (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        phone TEXT,
                        plan TEXT
                    )""")
        conn.commit()

init_db()

# ----- Login -----
@app.route("/", methods=["GET", "POST"])
def login():                
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        
        if username == ADMIN_USERNAME and check_password_hash(ADMIN_PASSWORD_HASH, password):
            session["user"] = username
            session.permanent = True
            flash("Login Sucessfull!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid credentials", "danger")
    
    return render_template("login.html")

# ----- Dashboard -----
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    
    with sqlite3.connect("database.db") as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM members")
        members = c.fetchall()
    
    return render_template("dashboard.html", members=members)

# ----- Add Member -----
@app.route("/add", methods=["GET", "POST"])
def add_member():
    if "user" not in session:
        return redirect(url_for("login"))
    
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        plan = request.form.get("plan", "").strip()
        
        if not name or not phone or not plan:
            flash("All fields are required!", "warning")
            return render_template("add_member.html")
        
        with sqlite3.connect("database.db") as conn:
            c = conn.cursor()
            c.execute("INSERT INTO members (name, phone, plan) VALUES (?, ?, ?)", (name, phone, plan))
            conn.commit()
        
        flash("Member added successfully!", "success")
        return redirect(url_for("dashboard"))
    
    return render_template("add_member.html")

# ----- Delete Member -----
@app.route("/delete/<int:id>")
def delete_member(id):
    if "user" not in session:
        return redirect(url_for("login"))
    
    with sqlite3.connect("database.db") as conn:
        c = conn.cursor()
        c.execute("DELETE FROM members WHERE id = ?", (id,))
        conn.commit()
    
    flash("Member deleted successfully!", "success")
    return redirect(url_for("dashboard"))

# ----- Logout -----
@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))

# ----- Test Route -----
@app.route("/test")
def test():
    return "Server is working fine"

# ----- Run App -----
if __name__ == "__main__":
    app.run(debug=True)