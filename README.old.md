# Expense Tracker API

A REST API for tracking personal expenses, built with **FastAPI**, **SQLAlchemy** and **JWT authentication**. Each user has a private set of expenses that can be created, edited, filtered, searched, paginated and summarised by month.

## Features

- User signup and login with hashed passwords (bcrypt) and JWT access tokens
- Full CRUD for expenses, always scoped to the logged-in user
- Filtering by category and date range, text search, and pagination
- Monthly summary with totals per category
- Input validation (positive amounts with max 2 decimals, email format, length limits)
- Interactive API docs at `/docs` (Swagger UI)
- Automated tests (pytest) running against an in-memory database
- Dockerfile for deployment

## Tech stack

Python 3.12 · FastAPI · SQLAlchemy 2 · Pydantic v2 · PyJWT · bcrypt · SQLite (local) / PostgreSQL (deployed) · pytest · Docker

## Project structure

```
app/
  main.py          # app setup, router registration, startup
  config.py        # settings from environment variables
  database.py      # engine, session, get_db dependency
  models.py        # User and Expense tables (one-to-many)
  schemas.py       # request/response validation models
  security.py      # password hashing and JWT helpers
  deps.py          # get_current_user dependency
  routers/
    auth.py        # /auth/signup, /auth/login, /auth/me
    expenses.py    # /expenses CRUD, filters, summary
tests/             # pytest suite
```

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs, create a user with `POST /auth/signup`, click **Authorize** and log in, then try the expense endpoints.

## Run the tests

```bash
pytest
```

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `SECRET_KEY` | dev-only value | Signs JWTs. **Set a long random value in production.** |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Token lifetime |
| `DATABASE_URL` | `sqlite:///./expenses.db` | Use a PostgreSQL URL when deployed |

## API overview

| Method | Path | Description |
|---|---|---|
| POST | `/auth/signup` | Create an account |
| POST | `/auth/login` | Get an access token (form fields `username` = email, `password`) |
| GET | `/auth/me` | Current user |
| POST | `/expenses` | Create an expense |
| GET | `/expenses` | List with `category`, `start_date`, `end_date`, `search`, `page`, `page_size` |
| GET | `/expenses/summary?month=YYYY-MM` | Totals for a month, grouped by category |
| GET | `/expenses/{id}` | Get one expense |
| PATCH | `/expenses/{id}` | Update some fields |
| DELETE | `/expenses/{id}` | Delete |
| GET | `/health` | Health check |

## Docker

```bash
docker build -t expense-tracker-api .
docker run -p 8000:8000 -e SECRET_KEY=change-me expense-tracker-api
```

## Deploy (Render or Railway)

1. Push this repo to GitHub.
2. Create a new **Web Service** from the repo, using the Dockerfile.
3. Create a free **PostgreSQL** database on the same platform and set `DATABASE_URL` to its connection string. (SQLite files are wiped on free tiers when the service restarts.)
4. Set `SECRET_KEY` to a long random string.
5. Open `/docs` on the live URL.

## Design decisions

- **Money is stored as `Numeric(10, 2)`**, not float, to avoid rounding errors.
- **Other users' expenses return 404, not 403**, so ids can't be probed.
- **Login errors are identical** for unknown email and wrong password, so accounts can't be enumerated.
- **Filtering and pagination happen in SQL**, not in Python, so large tables stay fast.

## Known limitations / next steps

- No migrations yet (tables are created on startup); Alembic would be the next step.
- No refresh tokens, rate limiting or email verification.
- Categories are plain strings; a separate `categories` table would allow renaming and per-category budgets.
