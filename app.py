
from flask import (
    Flask, render_template, request,
    redirect, url_for, session
)
import mysql.connector
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from mysql.connector import IntegrityError

app = Flask(__name__)
app.secret_key = "change-this-to-a-long-random-secret"


# MySQL Database Connection
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",  # Default XAMPP password
        database="smartgov_db",
        port=3306
    )


# Home Page
@app.route("/")
def home():
    return render_template("home.html")


# Citizen Registration
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        fullname = request.form.get("fullname", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get(
            "confirm_password", ""
        )

        if not fullname or not email or not password:
            return render_template(
                "register.html",
                error="Please fill in all required fields."
            )

        if password != confirm_password:
            return render_template(
                "register.html",
                error="Passwords do not match."
            )

        if len(password) < 8:
            return render_template(
                "register.html",
                error="Password must contain at least 8 characters."
            )

        hashed_password = generate_password_hash(password)

        try:
            db = get_db_connection()
            cursor = db.cursor()

            query = """
                INSERT INTO users (fullname, email, password)
                VALUES (%s, %s, %s)
            """

            cursor.execute(
                query,
                (fullname, email, hashed_password)
            )

            db.commit()

            cursor.close()
            db.close()

            return redirect(url_for("login"))

        except IntegrityError:
            return render_template(
                "register.html",
                error="This email is already registered."
            )

        except mysql.connector.Error as err:
            print("Database error:", err)
            return render_template(
                "register.html",
                error="Registration failed. Please try again."
            )

    return render_template("register.html")


# Citizen Login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        try:
            db = get_db_connection()
            cursor = db.cursor(dictionary=True)

            cursor.execute(
                "SELECT * FROM users WHERE email = %s",
                (email,)
            )

            user = cursor.fetchone()

            cursor.close()
            db.close()

            if user and check_password_hash(
                user["password"], password
            ):
                session["user_id"] = user["id"]
                session["fullname"] = user["fullname"]

                return redirect(url_for("home"))

            return render_template(
                "login.html",
                error="Invalid email address or password."
            )

        except mysql.connector.Error as err:
            print("Database error:", err)
            return render_template(
                "login.html",
                error="Unable to connect to the database."
            )

    return render_template("login.html")


# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


# Forgot Password
@app.route("/forgot-password")
def forgot_password():
    return "<h1>Forgot Password</h1><p>Password recovery will be developed next.</p>"


# Privacy Policy
@app.route("/privacy-policy")
def privacy_policy():
    return "<h1>Privacy Policy</h1>"


# Security Policy
@app.route("/security-policy")
def security_policy():
    return "<h1>Security Policy</h1>"


if __name__ == "__main__":
    app.run(debug=True)
