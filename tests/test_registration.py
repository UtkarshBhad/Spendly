import pytest
from werkzeug.security import check_password_hash

from database.db import get_db

VALID = {
    "name": "Asha Rao",
    "email": "asha@example.com",
    "password": "s3cretpass",
    "confirm_password": "s3cretpass",
}


def query(sql, params=()):
    conn = get_db()
    try:
        return conn.execute(sql, params).fetchall()
    finally:
        conn.close()


def user_count():
    return query("SELECT COUNT(*) FROM users")[0][0]


def test_get_shows_form(client):
    response = client.get("/register")

    assert response.status_code == 200
    assert b"Create your account" in response.data


def test_valid_registration_creates_user_and_redirects(client):
    response = client.post(
        "/register",
        data={**VALID, "name": "  Asha Rao ", "email": " Asha@Example.COM "},
    )

    assert response.status_code == 302
    assert response.headers["Location"] == "/login?registered=1"

    [user] = query("SELECT * FROM users WHERE email = ?", (VALID["email"],))
    assert user["name"] == VALID["name"]
    assert user["password_hash"] != VALID["password"]
    assert check_password_hash(user["password_hash"], VALID["password"])


def test_login_shows_success_message_only_after_registration(client):
    assert b"Account created" in client.get("/login?registered=1").data
    assert b"Account created" not in client.get("/login").data


def test_duplicate_email_in_another_case_is_rejected(client):
    before = user_count()

    response = client.post("/register", data={**VALID, "email": "DEMO@spendly.com"})

    assert response.status_code == 400
    assert b"already exists" in response.data
    assert user_count() == before


@pytest.mark.parametrize(
    "field, value, message",
    [
        ("name", "", b"All fields are required."),
        ("name", "   ", b"All fields are required."),
        ("email", "not-an-email", b"Enter a valid email address."),
        ("email", "asha@example", b"Enter a valid email address."),
        ("password", "1234567", b"at least 8 characters"),
        ("confirm_password", "", b"All fields are required."),
        ("confirm_password", "different-pass", b"Password did not match."),
        ("confirm_password", "S3cretpass", b"Password did not match."),
    ],
)
def test_invalid_input_is_rejected(client, field, value, message):
    before = user_count()

    response = client.post("/register", data={**VALID, field: value})

    assert response.status_code == 400
    assert message in response.data
    assert user_count() == before


def test_name_and_email_are_kept_but_password_is_not(client):
    response = client.post("/register", data={**VALID, "password": "short"})

    assert b'value="Asha Rao"' in response.data
    assert b'value="asha@example.com"' in response.data
    assert b'value="short"' not in response.data
