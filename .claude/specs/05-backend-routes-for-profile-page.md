# Spec: Backend Routes for Profile Page

## Overview
Connect the `/profile` page to the database. Step 4 built the layout using fixed sample data, so every signed-in user sees the same "Demo User" card and transactions. This step replaces that sample data with the signed-in user's own details, expenses and totals. It is the first step that reads expenses, and it lets the add, edit and delete steps (7 to 9) show their results on a real page.

## Depends on
- Step 1: Database setup (`users` and `expenses` tables, `CATEGORIES`, demo data)
- Step 2: Registration (`create_user()`)
- Step 3: Login and Logout (`session["user_id"]`)
- Step 4: Profile page design (`templates/profile.html`, the `inr` filter)

## Routes
No new routes. `GET /profile` (logged-in) keeps its path and access level and now reads from the database.

## Database changes
No database changes. `users` and `expenses` already hold every value the page shows.

Add these read helpers to `database/db.py`. Each closes its connection:
- `get_user_by_id(user_id)` — the user row, or `None`
- `get_recent_expenses(user_id, limit=10)` — the user's expenses, newest `date` first, then highest `id` first
- `get_category_totals(user_id)` — one row per category the user has spent in, with `category`, `total` (`SUM`) and `count` (`COUNT`)

## Templates
- **Create:** none
- **Modify:** `templates/profile.html` — the "Transactions" figure and the "Top category" check use a new `transaction_count` value instead of the length of the listed transactions

The route passes these values to the template:

| Name | Contents |
|---|---|
| `user` | `name`, `email`, `initials`, `member_since` |
| `transactions` | up to 10 most recent: `date`, `description`, `category`, `amount` |
| `transaction_count` | number of all the user's expenses |
| `total` | sum of all the user's expenses |
| `top_category` | category with the highest total |
| `breakdown` | list of `(category, amount)` pairs for all categories, largest first |

## Files to change
- `app.py` — the `profile()` route reads the database; remove the sample data
- `database/db.py` — the three helpers above
- `templates/profile.html`
- `tests/test_profile.py` — replace the assertions that depend on the sample data

## Files to create
No new files.

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Every expense query filters by `session["user_id"]`; never take a user id from the URL or a form
- SQL lives in `database/db.py`, not in `app.py`
- `total`, `transaction_count`, `top_category` and `breakdown` cover all of the user's expenses, not only the 10 listed
- If `session["user_id"]` matches no user, clear the session and redirect to `/login`
- `initials`: first letter of the first and last words of the name, uppercase; one letter for a one-word name
- `member_since`: month and year from `users.created_at`, for example "December 2026"
- Show expense dates as day, short month and year, for example "25 Dec 2026"
- A missing description shows as "—"
- A category not in `CATEGORIES` is counted and shown as "Other"
- Categories with equal totals keep the order of `CATEGORIES`
- Show money with the `inr` filter (₹), never `$`
- Tests use a temporary database by patching `database.db.DB_PATH`, never adding rows to `expense_tracker.db`

## Definition of done
- [ ] Visiting `/profile` while signed out redirects to `/login`
- [ ] Signed in as the demo user on a freshly seeded database, the page shows ₹7,439.50, 8 transactions and "Shopping" as top category
- [ ] A newly registered user sees their own name, email, initials and "member since" month
- [ ] A user with no expenses sees ₹0.00, 0 transactions, "—" as top category, "No transactions yet." and all 7 categories at ₹0.00
- [ ] One user never sees another user's expenses or totals
- [ ] A user with more than 10 expenses sees 10 rows, while the count and total include all of them
- [ ] The table is ordered newest first, including across months and years
- [ ] A session for a user who no longer exists redirects to `/login` without an error
- [ ] `pytest` passes, including the earlier tests
