import re

import pytest


@pytest.fixture
def signed_in(client):
    client.post("/login", data={"email": "demo@spendly.com", "password": "demo123"})
    return client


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

    dates = re.findall(r'class="profile-date">([^<]+)<', page)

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
