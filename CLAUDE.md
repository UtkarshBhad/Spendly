# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

"Spendly" — a Flask expense tracker built as a step-by-step teaching project. Much of the backend is intentionally unimplemented placeholders to be filled in by step number.

## Commands

```powershell
.\venv\Scripts\Activate.ps1      # activate venv (may need: Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned)
pip install -r requirements.txt
python app.py                    # dev server with debug on http://localhost:5001
pytest                           # tests (pytest + pytest-flask installed; no tests exist yet)
pytest path/to/test.py::test_name  # single test
```

No linter or build step is configured.

## Architecture

- `app.py` — single-file Flask app holding all routes. Real routes (`/`, `/login`, `/register`, `/terms`, `/privacy`) only render templates; no form handling or auth yet. Placeholder routes (`/logout`, `/profile`, `/expenses/add`, `/expenses/<id>/edit`, `/expenses/<id>/delete`) return stub strings labelled with the step that implements them (Steps 3, 4, 7, 8, 9).
- `database/db.py` — contains only a comment spec for Step 1: `get_db()` (SQLite connection with `row_factory` and foreign keys on), `init_db()` (`CREATE TABLE IF NOT EXISTS`), `seed_db()` (sample data). Follow that spec when implementing.
- `templates/` — Jinja templates extending `base.html` (navbar, fonts, `style.css`; provides `title`, `head`, `content` blocks). Links use `url_for(...)` with the route function names.
- `static/css/style.css` is the global stylesheet; `landing.css` is page-specific for the landing page (loaded via the `head` block). `static/js/main.js` is essentially empty.

Git history uses commit prefixes like `Landing: ...` for landing page work.
