import os
import re
import sqlite3
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from database.db import (
    CATEGORIES,
    create_user,
    get_category_totals,
    get_db,
    get_recent_expenses,
    get_user_by_email,
    get_user_by_id,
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


def category_totals(user_id):
    """Return (totals, count): spend for every category, and the number of expenses."""
    totals = dict.fromkeys(CATEGORIES, 0)
    count = 0
    for row in get_category_totals(user_id):
        category = row["category"] if row["category"] in totals else "Other"
        totals[category] += row["total"]
        count += row["count"]
    return totals, count


# --- section: transactions ---
def profile_transactions(user_id):
    """Return the recent transactions for the profile table."""
    return [
        {
            "date": date.fromisoformat(row["date"]).strftime("%d %b %Y"),
            "description": row["description"] or "—",
            "category": row["category"] if row["category"] in CATEGORIES else "Other",
            "amount": row["amount"],
        }
        for row in get_recent_expenses(user_id)
    ]
# --- end section: transactions ---


# --- section: summary ---
def profile_summary(user_id):
    """Return total, transaction_count and top_category."""
    totals, count = category_totals(user_id)
    return {
        "total": sum(totals.values()),
        "transaction_count": count,
        "top_category": max(totals, key=totals.get) if count else "—",
    }
# --- end section: summary ---


# --- section: breakdown ---
def profile_breakdown(user_id):
    """Return (category, amount) pairs for the breakdown, largest first."""
    totals, _ = category_totals(user_id)
    # sorted() is stable, so equal totals keep CATEGORIES order.
    return sorted(totals.items(), key=lambda item: item[1], reverse=True)
# --- end section: breakdown ---


@app.route("/profile")
def profile():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    row = get_user_by_id(user_id)
    if row is None:
        session.clear()
        return redirect(url_for("login"))

    words = row["name"].split()
    initials = words[0][0] + (words[-1][0] if len(words) > 1 else "")
    user = {
        "name": row["name"],
        "email": row["email"],
        "initials": initials.upper(),
        "member_since": datetime.fromisoformat(row["created_at"]).strftime("%B %Y"),
    }

    return render_template(
        "profile.html",
        user=user,
        transactions=profile_transactions(user_id),
        breakdown=profile_breakdown(user_id),
        **profile_summary(user_id),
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
