from flask import Flask, request, jsonify, render_template
import pyodbc
from flask_cors import CORS

app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# ---------------- INDEX PAGE ----------------
@app.route("/")
def index():
    return render_template("index.html")


# ---------------- LOGIN PAGE ----------------
@app.route("/login", methods=["GET"])
def login_page():
    # This should be your login HTML (the one you pasted: ServiceHub Pro)
    return render_template("login-premium.html")


# ---------------- SIGNUP PAGE ----------------
@app.route("/signup", methods=["GET"])
def signup_page():
    return render_template("signup.html")


# ---------------- SQL CONNECTION ----------------
conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost\\SQLEXPRESS;"
    "DATABASE=Nestel_service_db;"
    "UID=sa;"
    "PWD=Nec@123;"
)

def get_db():
    return pyodbc.connect(conn_str)


# ================================================================
# CUSTOMER SIGNUP (POST)
# ================================================================
@app.route("/signup", methods=["POST"])
def signup_customer():
    data = request.form
    first = data.get('firstName', '').strip()
    last = data.get('lastName', '').strip()
    email = (data.get('signupEmail') or data.get('email', '')).strip().lower()
    phone = data.get('phone', '').strip()
    password = (data.get('signupPassword') or data.get('password', '')).strip()

    if not (first and email and password):
        return jsonify({"success": False, "message": "First name, email, and password are required."})

    conn = None
    cur = None
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO Student (FirstName, LastName, Email, Phone, Password, Role)
            VALUES (?, ?, ?, ?, ?, 'customer')
        """, (first, last, email, phone, password))
        conn.commit()

        return jsonify({
            "success": True,
            "message": "Customer Registered!",
            "role": "customer",
            "name": first
        })
    except Exception as e:
        if conn is not None:
            conn.rollback()
        return jsonify({"success": False, "message": f"Database error: {str(e)}"})
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


# ================================================================
# WORKER SIGNUP
# ================================================================
@app.route("/signup/worker", methods=["POST"])
def signup_worker():
    data = request.form
    first = data.get('firstName', '').strip()
    last = data.get('lastName', '').strip()
    email = data.get('email', '').strip().lower()
    phone = data.get('phone', '').strip()
    password = data.get('password', '').strip()

    if not (first and email and password):
        return jsonify({"success": False, "message": "Required fields missing."})

    conn = None
    cur = None
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO Student (FirstName, LastName, Email, Phone, Password, Role)
            VALUES (?, ?, ?, ?, ?, 'worker')
        """, (first, last, email, phone, password))
        conn.commit()
        return jsonify({"success": True, "message": "Worker Registered!", "role": "worker", "name": first})
    except Exception as e:
        if conn is not None:
            conn.rollback()
        return jsonify({"success": False, "message": f"Database error: {str(e)}"})
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


# ================================================================
# ADMIN SIGNUP
# ================================================================
@app.route("/signup/admin", methods=["POST"])
def signup_admin():
    data = request.form
    first = data.get('firstName', '').strip()
    last = data.get('lastName', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '').strip()

    if not (first and email and password):
        return jsonify({"success": False, "message": "Required fields missing."})

    conn = None
    cur = None
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO Student (FirstName, LastName, Email, Password, Role)
            VALUES (?, ?, ?, ?, 'admin')
        """, (first, last, email, password))
        conn.commit()
        return jsonify({"success": True, "message": "Admin Registered!", "role": "admin", "name": first})
    except Exception as e:
        if conn is not None:
            conn.rollback()
        return jsonify({"success": False, "message": f"Database error: {str(e)}"})
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


# ================================================================
# LOGIN (POST)
# ================================================================
@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "").strip()
    role = request.form.get("role", "").strip().lower()

    if not (email and password and role):
        return jsonify({"success": False, "message": "All fields are required."})

    conn = None
    cur = None
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT FirstName, Role
            FROM Student
            WHERE LOWER(Email) = LOWER(?)
              AND Password = ?
              AND LOWER(Role) = LOWER(?)
        """, (email, password, role))
        user = cur.fetchone()

        if user:
            return jsonify({
                "success": True,
                "message": "Login Successful",
                "name": user[0],
                "role": user[1].strip().lower()
            })

        return jsonify({"success": False, "message": "Invalid credentials or role."})

    except Exception as e:
        return jsonify({"success": False, "message": f"Database error: {str(e)}"})
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


# ================================================================
# DASHBOARD ROUTES (MATCHING FRONTEND REDIRECTS)
# ================================================================
# Customer dashboard => /dashcu.html
@app.route("/dashcu.html")
def customer_dashboard():
    # Must have templates/dashcu.html
    return render_template("dashcu.html")


# Worker dashboard => /dashboard/worker
@app.route("/dashboard/worker")
def worker_dashboard():
    # Must have templates/worker-dash-updated.html
    return render_template("worker-dash-updated.html")


# Admin dashboard => /dashboard/admin
@app.route("/dashboard/admin")
def admin_dashboard():
    # Must have templates/admin-dashboard.html
    return render_template("admin-dashboard.html")


# ================================================================
if __name__ == "__main__":
    app.run(debug=True)
