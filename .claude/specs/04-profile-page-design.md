# Spec: Profile Page Design

## Overview
Replace the `/profile` placeholder with a designed page that shows who the user is, what they have spent, their recent transactions and a breakdown by category. This step is about layout and styling only: the page renders fixed sample data from the route and reads nothing from the database, so the design can be settled before real queries are connected in a later step.

## Depends on
- Step 1: Database setup (`CATEGORIES` in `database/db.py`)
- Step 3: Login and Logout (`session["user_id"]`, signed-in navbar)

## Routes
- `GET /profile` — show the profile page; a signed-out visitor is redirected to `/login` — logged-in (replaces the placeholder)

## Database changes
No database changes.

## Templates
- **Create:** `templates/profile.html`, with four parts:
  - User card: initials, name, email, "member since"
  - Summary figures: total spent, number of transactions, top category
  - Transaction table: date, description, category badge, amount, newest first
  - Category breakdown: every category with its amount and a bar showing its share of the total, largest first
- **Modify:** `templates/base.html` — the signed-in user's name in the navbar links to `url_for('profile')`

The route passes these values to the template:

| Name | Contents |
|---|---|
| `user` | `name`, `email`, `initials`, `member_since` |
| `transactions` | list of `date`, `description`, `category`, `amount` |
| `total` | sum of the transaction amounts |
| `top_category` | name of the category with the highest total |
| `breakdown` | list of `(category, amount)` pairs, largest first |

## Files to change
- `app.py` — the `profile()` route, the `CATEGORIES` import and an `inr` template filter
- `templates/base.html`
- `static/css/style.css` — `--info`, `--info-light`, `--plum`, `--plum-light`, `--teal`, `--teal-light` variables, a shared `:focus-visible` style, and the navbar name link, which must stay visible on small screens

## Files to create
- `templates/profile.html`
- `templates/_category_icons.html` — one inline SVG icon per category, shown in the badges and the breakdown (no icon library)
- `static/css/profile.css` — page styles, loaded through the `head` block
- `tests/test_profile.py`

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Use sample data only; do not query the database in the profile route
- The card shows the sample user ("Demo User") whoever is signed in; the navbar still shows the real name
- Show money in INR with the ₹ symbol, two decimals and Indian digit grouping (the `inr` filter, e.g. ₹1,24,500.50), never `$`
- Link with `url_for(...)`
- One colour per category, for both badge and bar: Food `--accent-2`, Transport `--info`, Bills `--plum`, Health `--accent`, Entertainment `--danger`, Shopping `--teal`, Other `--ink-muted`
- No inline `<style>` blocks
- Tests use a temporary database by patching `database.db.DB_PATH`

## Definition of done
- [ ] Visiting `/profile` while signed out redirects to `/login`
- [ ] Signed in, `/profile` returns 200 and shows all four parts
- [ ] The user card shows "DU", "Demo User", "demo@spendly.com" and "December 2026"
- [ ] The summary shows a total of ₹7,439.50, 8 transactions and "Shopping" as top category
- [ ] The table lists 8 transactions, newest (25 Dec) first, each with a category badge
- [ ] The breakdown lists all 7 categories, from Shopping (₹2,299.00) down to Transport (₹180.00)
- [ ] Clicking the name in the navbar opens `/profile`
- [ ] On a 375px-wide screen the page has no horizontal page scroll, and the name and "Sign out" stay visible
- [ ] `pytest` passes, including the earlier tests
