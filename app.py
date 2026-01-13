from flask import Flask, render_template, request, redirect, session
import pyodbc
import hashlib
import joblib
import os

app = Flask(__name__)
app.secret_key = "health_ai_secret"

# ---------- LOAD MODEL ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model = joblib.load(os.path.join(BASE_DIR, "model.pkl"))

# ---------- SQL SERVER CONNECTION ----------
conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=DESKTOP-4URTFLV\\SQLEXPRESS;"
    "SERVER=localhost;"
    "DATABASE=health_ai;"
    "Trusted_Connection=yes;"
)
cursor = conn.cursor()

# ---------- ROUTES ----------

@app.route("/")
def login():
    return render_template("login.html")

@app.route("/register")
def register():
    return render_template("register.html")

@app.route("/register_user", methods=["POST"])
def register_user():
    name = request.form["name"]
    email = request.form["email"]
    password = hashlib.sha256(request.form["password"].encode()).hexdigest()

    cursor.execute(
        "INSERT INTO users (name, email, password, role) VALUES (?,?,?,'user')",
        (name, email, password)
    )
    conn.commit()
    return redirect("/")

@app.route("/login_user", methods=["POST"])
def login_user():
    email = request.form["email"]
    password = hashlib.sha256(request.form["password"].encode()).hexdigest()
    role = request.form["role"]

    cursor.execute(
        "SELECT * FROM users WHERE email=? AND password=? AND role=?",
        (email, password, role)
    )
    user = cursor.fetchone()

    if user:
        session["user_id"] = user.id
        session["role"] = role

        if role == "admin":
            return redirect("/admin_dashboard")
        else:
            return redirect("/dashboard")

    return "Invalid Login Details"

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/")
    return render_template("dashboard.html")

@app.route("/health_form")
def health_form():
    if "user_id" not in session:
        return redirect("/")
    return render_template("health_form.html")

@app.route("/predict", methods=["POST"])
def predict():
    age = int(request.form["age"])
    sugar = float(request.form["sugar"])
    bp = int(request.form["bp"])
    weight = float(request.form["weight"])
    height = float(request.form["height"])

    result = model.predict([[age, sugar, bp, weight, height]])[0]

    cursor.execute(
        "INSERT INTO health_records (user_id, age, sugar, bp, weight, height, prediction) VALUES (?,?,?,?,?,?,?)",
        (session["user_id"], age, sugar, bp, weight, height, result)
    )
    conn.commit()

    return render_template("result.html", prediction=result)

@app.route("/admin_dashboard")
def admin_dashboard():
    if "role" not in session or session["role"] != "admin":
        return redirect("/")
    return "<h2>Admin Dashboard (Coming Soon)</h2>"

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
