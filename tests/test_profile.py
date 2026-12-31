import re
from datetime import datetime

import pytest

from database import db


@pytest.fixture
def signed_in(client):
    # The seed uses the current time; fix it so "member since" is predictable.
    execute("UPDATE users SET created_at = '2026-12-01 10:00:00'")
    client.post("/login", data={"email": "demo@spendly.com", "password": "demo123"})
    return client


def execute(sql, params=()):
    conn = db.get_db()
    try:
        with conn:
            conn.execute(sql, params)
    finally:
        conn.close()


def sign_in_new_user(client, name="Asha Rao", email="asha@example.com"):
    user_id = db.create_user(name, email, "password123")
    client.post("/login", data={"email": email, "password": "password123"})
    return user_id


def add_expense(user_id, amount, category="Food", day="2026-12-10", description="Item"):
    execute(
        "INSERT INTO expenses (user_id, amount, category, date, description) "
        "VALUES (?, ?, ?, ?, ?)",
        (user_id, amount, category, day, description),
    )


def profile_page(client):
    return client.get("/profile").get_data(as_text=True)


def figure(page, label):
    return re.search(rf"{label}</dt>\s*<dd>([^<]*)</dd>", page).group(1)


def cells(page, name):
    return re.findall(rf'class="profile-{name}">([^<]*)<', page)


def test_signed_out_is_redirected_to_login(client):
    response = client.get("/profile")

    assert response.status_code == 302
    assert response.headers["Location"] == "/login"


def test_shows_user_card_and_summary(signed_in):
    response = signed_in.get("/profile")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    for text in ("DU", "Demo User", "demo@spendly.com", "December 2026", "₹7,439.50"):
        assert text in page
    assert re.search(r"Top category</dt>\s*<dd>Shopping</dd>", page)
    assert re.search(r"Transactions</dt>\s*<dd>8</dd>", page)


def test_transactions_are_listed_newest_first(signed_in):
    page = signed_in.get("/profile").get_data(as_text=True)

    dates = [datetime.strptime(d, "%d %b %Y") for d in cells(page, "date")]

    assert len(dates) == 8
    assert dates == sorted(dates, reverse=True)
    assert page.count('class="profile-badge ') == 8


def test_breakdown_lists_every_category_largest_first(signed_in):
    page = signed_in.get("/profile").get_data(as_text=True)

    names = re.findall(r'<li class="cat-(\w+)">', page)

    assert names == [
        "shopping",
        "bills",
        "food",
        "health",
        "entertainment",
        "other",
        "transport",
    ]


def test_navbar_name_links_to_profile(signed_in):
    assert b'href="/profile" class="nav-user"' in signed_in.get("/").data


def test_new_user_sees_own_card_and_empty_state(client):
    sign_in_new_user(client, name="asha devi rao")
    execute("UPDATE users SET created_at = '2025-03-05 00:00:00' WHERE email = 'asha@example.com'")

    page = profile_page(client)

    for text in ("asha devi rao", "asha@example.com", ">AR<", "March 2025"):
        assert text in page
    assert "Demo User" not in page
    assert figure(page, "Total spent") == "₹0.00"
    assert figure(page, "Transactions") == "0"
    assert figure(page, "Top category") == "—"
    assert "No transactions yet." in page
    assert page.count('class="profile-breakdown-amount">₹0.00<') == 7


def test_one_word_name_has_one_initial(client):
    sign_in_new_user(client, name="asha")

    assert ">A</div>" in profile_page(client)


def test_users_only_see_their_own_expenses(client):
    user_id = sign_in_new_user(client)
    add_expense(user_id, 75, description="Only mine")

    page = profile_page(client)

    assert cells(page, "description") == ["Only mine"]
    assert figure(page, "Total spent") == "₹75.00"


def test_lists_ten_but_counts_all(client):
    user_id = sign_in_new_user(client)
    for day in range(1, 13):
        add_expense(user_id, 100, day=f"2026-12-{day:02d}")

    page = profile_page(client)

    assert len(cells(page, "date")) == 10
    assert figure(page, "Transactions") == "12"
    assert figure(page, "Total spent") == "₹1,200.00"


def test_orders_across_months_and_years(client):
    user_id = sign_in_new_user(client)
    for day in ("2026-02-01", "2025-12-31", "2026-11-15"):
        add_expense(user_id, 10, day=day)

    assert cells(profile_page(client), "date") == [
        "15 Nov 2026",
        "01 Feb 2026",
        "31 Dec 2025",
    ]


def test_handles_missing_description_unknown_category_and_ties(client):
    user_id = sign_in_new_user(client)
    add_expense(user_id, 50, category="Pets", description=None)
    add_expense(user_id, 50, category="Transport")

    page = profile_page(client)

    assert "—" in cells(page, "description")
    assert "cat-pets" not in page
    assert figure(page, "Top category") == "Transport"
    assert re.findall(r'<li class="cat-(\w+)">', page)[:2] == ["transport", "other"]


def test_session_for_deleted_user_redirects_to_login(client):
    sign_in_new_user(client)
    execute("DELETE FROM users WHERE email = 'asha@example.com'")

    response = client.get("/profile")

    assert response.status_code == 302
    assert response.headers["Location"] == "/login"
    with client.session_transaction() as session:
        assert "user_id" not in session


@pytest.mark.parametrize(
    "value, expected",
    [
        (0, "₹0.00"),
        (999.999, "₹1,000.00"),
        (124500.5, "₹1,24,500.50"),
        (12345678, "₹1,23,45,678.00"),
        (-1500, "-₹1,500.00"),
    ],
)
def test_inr_filter(app, value, expected):
    assert app.jinja_env.filters["inr"](value) == expected
