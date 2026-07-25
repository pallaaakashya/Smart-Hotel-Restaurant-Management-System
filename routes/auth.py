from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash
from utils.db import query

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        print("=" * 60)
        print("Username Entered :", username)
        print("Password Entered :", password)

        user = query(
            "SELECT * FROM users WHERE username=?",
            (username,),
            one=True
        )

        print("User Found :", user)

        if user:

            print("User ID :", user["id"])
            print("Username :", user["username"])
            print("Role :", user["role"])
            print("Password Hash :", user["password_hash"])

            password_match = check_password_hash(
                user["password_hash"],
                password
            )

            print("Password Match :", password_match)

            if password_match:

                session["user_id"] = user["id"]
                session["username"] = user["username"]
                session["role"] = user["role"]

                print("Login Successful")
                print("=" * 60)

                return redirect(url_for("dashboard.dashboard"))

        print("Login Failed")
        print("=" * 60)

        flash("Invalid username or password", "error")

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():

    session.clear()

    flash("Logged out successfully.", "success")

    return redirect(url_for("auth.login"))


def require_roles(*roles):

    def decorator(f):

        from functools import wraps

        @wraps(f)
        def wrapped(*args, **kwargs):

            if "user_id" not in session:

                flash("Please login first.", "error")

                return redirect(url_for("auth.login"))

            if (
                session.get("role") not in roles
                and session.get("role") != "admin"
            ):

                flash(
                    "You don't have permission to access this page.",
                    "error"
                )

                return redirect(url_for("dashboard.dashboard"))

            return f(*args, **kwargs)

        return wrapped

    return decorator