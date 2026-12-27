import os
import re
import sqlite3
from decimal import ROUND_HALF_UP, Decimal

from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from database.db import (
    CATEGORIES,
    create_user,
    get_db,
    get_user_by_email,
    init_db,
    seed_db,
)

EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
MIN_PASSWORD_LENGTH = 8
DEV_ONLY_SECRET_KEY = "dev-only-insecure-secret-key"

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or DEV_ONLY_SECRET_KEY

with app.app_context():
    init_db()
    seed_db()


@app.template_filter("inr")
def inr(value):
    """Format an amount as rupees with Indian digit grouping."""
    amount = Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    sign = "-" if amount < 0 else ""
    whole, paise = f"{abs(amount):.2f}".split(".")
    head, tail = whole[:-3], whole[-3:]
    groups = []
    while head:
        groups.insert(0, head[-2:])
        head = head[:-2]
    return f"{sign}₹{','.join(groups + [tail])}.{paise}"


# ------------------------------------------------------------------ #
# Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("landing"))

    if request.method == "GET":
        return render_template("register.html")

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    error = None
    if not (name and email and password and confirm_password):
        error = "All fields are required."
    elif not EMAIL_PATTERN.fullmatch(email):
        error = "Enter a valid email address."
    elif len(password) < MIN_PASSWORD_LENGTH:
        error = f"Password must be at least {MIN_PASSWORD_LENGTH} characters."
    elif password != confirm_password:
        error = "Password did not match."
    else:
        try:
            create_user(name, email, password)
        except sqlite3.IntegrityError:
            error = "An account with that email already exists."

    if error:
        return render_template("register.html", error=error, name=name, email=email), 400

    return redirect(url_for("login", registered=1))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        if session.get("user_id"):
            return redirect(url_for("landing"))
        return render_template("login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not (email and password):
        return render_template("login.html", error="All fields are required.", email=email), 400

    user = get_user_by_email(email)
    if user is None or not check_password_hash(user["password_hash"], password):
        return render_template("login.html", error="Invalid email or password.", email=email), 401

    session.clear()
    session["user_id"] = user["id"]
    session["user_name"] = user["name"]
    return redirect(url_for("landing"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


@app.route("/profile")
def profile():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    # Sample data only: the database is not read in this step.
    user = {
        "name": "Demo User",
        "email": "demo@spendly.com",
        "initials": "DU",
        "member_since": "December 2026",
    }
    # (date, description, category, amount in INR), newest first.
    rows = [
        ("25 Dec", "Groceries", "Food", 1240.50),
        ("20 Dec", "Gift wrap", "Other", 300.00),
        ("15 Dec", "Shoes", "Shopping", 2299.00),
        ("11 Dec", "Movie ticket", "Entertainment", 500.00),
        ("08 Dec", "Pharmacy", "Health", 650.00),
        ("05 Dec", "Auto fare", "Transport", 180.00),
        ("03 Dec", "Lunch", "Food", 420.00),
        ("01 Dec", "Electricity bill", "Bills", 1850.00),
    ]
    transactions = [
        {"date": day, "description": description, "category": category, "amount": amount}
        for day, description, category, amount in rows
    ]

    totals = dict.fromkeys(CATEGORIES, 0)
    for transaction in transactions:
        totals[transaction["category"]] += transaction["amount"]
    breakdown = sorted(totals.items(), key=lambda item: item[1], reverse=True)

    return render_template(
        "profile.html",
        user=user,
        transactions=transactions,
        total=sum(totals.values()),
        top_category=breakdown[0][0],
        breakdown=breakdown,
    )


# ------------------------------------------------------------------ #
# Placeholder routes — students will implement these                  #
# ------------------------------------------------------------------ #

@app.route("/expenses/add")
def add_expense():
    return "Add expense — coming in Step 7"


@app.route("/expenses/<int:id>/edit")
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
def delete_expense(id):
    return "Delete expense — coming in Step 9"


if __name__ == "__main__":
    app.run(debug=True, port=5001)
