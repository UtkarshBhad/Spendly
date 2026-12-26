# Spec: Registration

## Overview
Make the existing `/register` page functional. Step 1 created the `users` table, but the form currently posts to a route that only accepts `GET`. This step validates the submitted details, stores a new user with a hashed password, and sends them to the sign-in page. It is the first step that writes user data, and login depends on it.

## Depends on
- Step 1: Database setup (`database/db.py`, `users` table)

## Routes
- `GET /register` — show the registration form — public (existing)
- `POST /register` — validate input, create the user, redirect to `/login?registered=1` — public (new method on the existing route)

No auto-login and no session handling: that belongs to the login step.

## Database changes
No database changes. `users` already has `name`, `email` (`UNIQUE NOT NULL`), `password_hash` and `created_at`.

Add one helper to `database/db.py`:
- `create_user(name, email, password)` — hashes the password, inserts the row, closes the connection and returns the new id. A duplicate email raises `sqlite3.IntegrityError`.

## Templates
- **Create:** none
- **Modify:**
  - `templates/register.html` — form action uses `url_for('register')`; keep the typed name and email after an error (never the password); add `minlength="8"` to the password input; add a Confirm Password field below Password
  - `templates/login.html` — show "Account created. Please sign in." when `registered=1` is in the query string

## Files to change
- `app.py`
- `database/db.py`
- `templates/register.html`
- `templates/login.html`
- `static/css/style.css` — style for the success message

## Files to create
- `tests/test_registration.py`

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Validate on the server, not only in the browser:
  - strip `name` and `email`, and lowercase `email`
  - all four fields (including Confirm Password) are required
  - `email` must look like an email address
  - `password` must be at least 8 characters (do not strip it)
  - `confirm_password` must match `password` exactly, otherwise show "Password did not match."
- On a validation failure or duplicate email, re-render `register.html` with `error` set and status 400
- Detect duplicates by catching `sqlite3.IntegrityError`, not only by checking first
- Redirect after a successful POST
- Tests use a temporary database by patching `database.db.DB_PATH`, never adding rows to `expense_tracker.db`

## Definition of done
- [ ] `GET /register` shows the form
- [ ] Valid details redirect to `/login` with the success message
- [ ] The new row in `users` holds a hash, not the plain password
- [ ] Registering an existing email, in any letter case, shows an error and adds no row
- [ ] An empty or whitespace-only name shows an error
- [ ] An invalid email shows an error
- [ ] A password under 8 characters shows an error, even when browser validation is bypassed
- [ ] Mismatched Password and Confirm Password show "Password did not match." and add no row
- [ ] Name and email stay filled in after an error; password is cleared
- [ ] `pytest` passes
