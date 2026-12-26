from flask import Flask, render_template, request, redirect, session
from stego import encode_message, decode_message
import os
import uuid

app = Flask(__name__)

app.secret_key = "secretkey"

UPLOAD_FOLDER = "static/generated"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# =========================
# USERS
# =========================

users = {}
# =========================
# HOME
# =========================

@app.route("/")
def home():

    return redirect("/login")

# =========================
# SIGNUP
# =========================

@app.route("/signup", methods=["GET", "POST"])
def signup():

    message = ""
    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username in users:

            message = "User already exists"

        else:

            users[username] = password

            return redirect("/login")

    return render_template(
        "signup.html",
        message=message
    )
# =========================
# LOGIN
# =========================

@app.route("/login", methods=["GET", "POST"])
def login():

    error = ""

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username in users and users[username] == password:

            session["user"] = username

            return redirect("/dashboard")
        else:

            error = "Invalid Credentials"

    return render_template(
        "login.html",
        error=error
    )

# =========================
# DASHBOARD
# =========================

@app.route("/dashboard")
def dashboard():

    if "user" not in session:

        return redirect("/login")

    with open("public_key.pem", "r") as f:
        public_key = f.read()       
    with open("private_key.pem", "r") as f:
        private_key = f.read()

    return render_template(
        "dashboard.html",
        public_key=public_key,
        private_key=private_key
    )

# =========================
# ENCODE
# =========================

@app.route("/encode", methods=["GET", "POST"])
def encode():

    image_path = None

    if request.method == "POST":
        prompt = request.form["prompt"]

        secret_message = request.form[
            "secret_message"
        ]

        filename = f"{uuid.uuid4().hex}.png"

        image_path = encode_message(
            prompt,
            secret_message,
            filename
        )

    return render_template(
        "encode.html",
        image_path=image_path
    )

# =========================
# DECODE
# =========================

@app.route("/decode", methods=["GET", "POST"])
def decode():

    secret_message = None

    error = None

    if request.method == "POST":

        try:

            file = request.files["image"]

            filepath = os.path.join(
                UPLOAD_FOLDER,
                file.filename
                 )

            file.save(filepath)

            secret_message = decode_message(filepath)

        except Exception as e:

            error = f"Decode Error: {str(e)}"

    return render_template(
        "decode.html",
        secret_message=secret_message,
        error=error
    )
# =========================
# LOGOUT
# =========================

@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect("/login")

# =========================
# 404
# =========================

@app.errorhandler(404)
def page_not_found(error):

    return render_template("404.html"), 404
# =========================
# RUN
# =========================

if __name__ == "__main__":

    app.run(debug=True)