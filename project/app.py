from flask import Flask, render_template, request, redirect, session
import sqlite3, os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "secret123"

UPLOAD_FOLDER = os.path.join("static", "uploads")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ADMIN
ADMIN_EMAIL = "admin@gmail.com"
ADMIN_PASSWORD = "admin123"

# DATABASE
def init_db():
    conn = sqlite3.connect("db.db")
    c = conn.cursor()

    c.execute("CREATE TABLE IF NOT EXISTS users(name,email,password)")
    
    c.execute("""CREATE TABLE IF NOT EXISTS items(
        name,desc,category,location,date,status,image,email
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS claims(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_name TEXT,
        owner_email TEXT,
        requester_email TEXT,
        status TEXT
    )""")

    conn.commit()
    conn.close()

init_db()

# HOME
@app.route("/")
def home():
    conn = sqlite3.connect("db.db")
    c = conn.cursor()
    c.execute("SELECT * FROM items")
    data = c.fetchall()
    conn.close()
    return render_template("index.html", data=data)

# REGISTER
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        conn = sqlite3.connect("db.db")
        c = conn.cursor()
        c.execute("INSERT INTO users VALUES(?,?,?)",(
            request.form["name"],
            request.form["email"],
            request.form["password"]
        ))
        conn.commit()
        conn.close()
        return redirect("/login")
    return render_template("register.html")

# LOGIN
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        conn = sqlite3.connect("db.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email=? AND password=?",(
            request.form["email"],
            request.form["password"]
        ))
        user = c.fetchone()
        conn.close()

        if user:
            session["user"] = request.form["email"]
            return redirect("/dashboard")

    return render_template("login.html")

# DASHBOARD
@app.route("/dashboard", methods=["GET","POST"])
def dashboard():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        file = request.files.get("image")
        filename = ""

        if file and file.filename != "":
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        conn = sqlite3.connect("db.db")
        c = conn.cursor()
        c.execute("INSERT INTO items VALUES(?,?,?,?,?,?,?,?)",(
            request.form["name"],
            request.form["desc"],
            request.form["category"],
            request.form["location"],
            request.form["date"],
            request.form["status"],
            filename,
            session["user"]
        ))
        conn.commit()
        conn.close()

    conn = sqlite3.connect("db.db")
    c = conn.cursor()
    c.execute("SELECT * FROM items")
    data = c.fetchall()
    conn.close()

    return render_template("dashboard.html", data=data)

# DELETE ITEM (✅ FIXED POSITION)
@app.route("/delete_item/<name>", methods=["POST"])
def delete_item(name):

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("db.db")
    c = conn.cursor()
    c.execute("DELETE FROM items WHERE name=? AND email=?", (name, session["user"]))
    conn.commit()
    conn.close()

    return redirect("/dashboard")

# CLAIM
@app.route("/claim/<item_name>/<owner_email>")
def claim(item_name, owner_email):

    if "user" not in session:
        return redirect("/login")

    if session["user"] == owner_email:
        return redirect("/dashboard")

    conn = sqlite3.connect("db.db")
    c = conn.cursor()

    c.execute("""SELECT * FROM claims 
                 WHERE item_name=? AND requester_email=?""",
              (item_name, session["user"]))

    if not c.fetchone():
        c.execute("""INSERT INTO claims(item_name, owner_email, requester_email, status)
                     VALUES(?,?,?,?)""",
                  (item_name, owner_email, session["user"], "Pending"))
        conn.commit()

    conn.close()
    return redirect("/dashboard")

# REQUESTS
@app.route("/requests")
def requests_page():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("db.db")
    c = conn.cursor()
    c.execute("SELECT * FROM claims WHERE owner_email=?", (session["user"],))
    data = c.fetchall()
    conn.close()

    return render_template("requests.html", data=data)

# ADMIN LOGIN
@app.route("/admin", methods=["GET","POST"])
def admin():
    if request.method == "POST":
        if request.form["email"] == ADMIN_EMAIL and request.form["password"] == ADMIN_PASSWORD:
            session["admin"] = ADMIN_EMAIL
            return redirect("/admin_dashboard")
    return render_template("admin_login.html")

# ADMIN DASHBOARD
@app.route("/admin_dashboard")
def admin_dashboard():

    if "admin" not in session:
        return redirect("/admin")

    conn = sqlite3.connect("db.db")
    c = conn.cursor()
    c.execute("SELECT * FROM claims")
    data = c.fetchall()
    conn.close()

    return render_template("admin_dashboard.html", data=data)

# DELETE CLAIM
@app.route("/delete_claim/<int:id>")
def delete_claim(id):

    if "admin" not in session:
        return redirect("/admin")

    conn = sqlite3.connect("db.db")
    c = conn.cursor()
    c.execute("DELETE FROM claims WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/admin_dashboard")

# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/admin_logout")
def admin_logout():
    session.pop("admin", None)
    return redirect("/admin")

# RUN APP
if __name__ == "__main__":
    app.run(debug=True)
    # APPROVE CLAIM
@app.route("/approve_claim/<int:id>")
def approve_claim(id):

    if "admin" not in session:
        return redirect("/admin")

    conn = sqlite3.connect("db.db")
    c = conn.cursor()

    c.execute("UPDATE claims SET status='Approved' WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/admin_dashboard")


# REJECT CLAIM
@app.route("/reject_claim/<int:id>")
def reject_claim(id):

    if "admin" not in session:
        return redirect("/admin")

    conn = sqlite3.connect("db.db")
    c = conn.cursor()

    c.execute("UPDATE claims SET status='Rejected' WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/admin_dashboard")