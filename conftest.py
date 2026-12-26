import pytest

from database import db


@pytest.fixture
def app(tmp_path, monkeypatch):
    # Patch before importing app: the import runs init_db() and seed_db().
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")

    from app import app as flask_app

    db.init_db()
    db.seed_db()
    flask_app.config.update(TESTING=True)
    return flask_app
