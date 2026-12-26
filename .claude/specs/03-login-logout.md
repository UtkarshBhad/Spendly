# Spec: Login and Logout

## Overview
Make the existing `/login` page and the `/logout` placeholder functional. Registration (Step 2) stores users but nothing can sign them in. This step checks the submitted email and password against the stored hash, remembers the user in Flask's signed session cookie, and lets them sign out. Profile and expense features (Step 4 onwards) depend on knowing who is signed in.

## Depends on
- Step 1: Database setup (`users` table, `get_db()`, demo user)
- Step 2: Registration (`create_user()`, lowercased emails, `/login?registered=1` redirect)

## Routes
- `GET /login` — show the sign-in form; a signed-in user is redirected to `/` — public (existing)
- `POST /login` — check credentials, start the session, redirect to `/` — public (new method on the existing route)
- `GET /logout` — clear the session, redirect to `/login` — public, harmless when not signed in (replaces the placeholder)

The redirect goes to the landing page because `/profile` is still a placeholder until Step 4.

## Database changes
No database changes. `users` already has `email` (`UNIQUE`) and `password_hash`.

Add one helper to `database/db.py`:
- `get_user_by_email(email)` — returns the matching row, or `None`, and closes the connection.

## Templates
- **Create:** none
- **Modify:**
  - `templates/login.html` — form action uses `url_for('login')`; keep the typed email after an error (never the password); hide the "Account created" message when there is an error
  - `templates/base.html` — when `session.user_id` is set, the navbar shows the user's name and a "Sign out" link to `url_for('logout')` in place of "Sign in" and "Get started"

## Files to change
- `app.py`
- `database/db.py`
- `templates/login.html`
- `templates/base.html`
- `static/css/style.css` — navbar styles for the signed-in state; "Sign out" must stay visible on small screens, where `.nav-links a:not(.nav-cta)` is currently hidden

## Files to create
- `tests/test_login_logout.py`

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Set `app.secret_key` from the `SECRET_KEY` environment variable, with a clearly named development-only fallback
- Verify passwords with `werkzeug.security.check_password_hash`
- Strip and lowercase `email`; do not strip `password`
- Do not apply the 8-character minimum at login (the demo password `demo123` is 7 characters)
- An unknown email and a wrong password show the same message, "Invalid email or password.", with status 401
- A missing email or password shows "All fields are required." with status 400
- Call `session.clear()` before storing anything at login, and again at logout
- Store only `user_id` and `user_name` in the session, never the password or hash
- Redirect after a successful POST
- Tests use a temporary database by patching `database.db.DB_PATH`, never adding rows to `expense_tracker.db`

## Definition of done
- [ ] `GET /login` shows the form
- [ ] `demo@spendly.com` / `demo123` signs in and lands on `/`
- [ ] A newly registered user can sign in, with the email typed in any letter case
- [ ] A wrong password and an unknown email show the same error
- [ ] Empty fields show an error, even when browser validation is bypassed
- [ ] The email stays filled in after an error; the password is cleared
- [ ] While signed in, the navbar shows the name and "Sign out" on every page, including on a narrow screen
- [ ] While signed in, visiting `/login` redirects to `/`
- [ ] "Sign out" returns to `/login` and the navbar shows "Sign in" and "Get started" again
- [ ] Visiting `/logout` while signed out redirects to `/login` without an error
- [ ] `pytest` passes, including the registration tests
