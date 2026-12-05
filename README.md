# 💰 Expense Tracker API

A RESTful Expense Tracker API built with **Python, FastAPI, SQLAlchemy,
and SQLite**. It allows users to securely manage personal expenses using
JWT-based authentication.

Users can create, view, update, delete, search, and filter expenses, and
generate monthly spending summaries.

## Features

-   User registration and login
-   Password hashing and JWT authentication
-   Create, read, update, and delete expenses
-   Filter expenses by category and date range
-   Search expenses by title or notes
-   Pagination
-   Monthly expense summaries by category
-   Input validation
-   Interactive API documentation with Swagger UI
-   Automated tests with Pytest
-   Docker support

## Technologies

-   Python
-   FastAPI
-   SQLAlchemy
-   SQLite
-   Pydantic
-   JWT
-   bcrypt
-   Pytest
-   Docker

## Project structure

``` text
expense-tracker-api/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── security.py
│   ├── deps.py
│   └── routers/
│       ├── auth.py
│       └── expenses.py
├── tests/
├── requirements.txt
├── Dockerfile
└── README.md
```

## Run locally on Windows

Open a terminal in the project folder and run these commands:

### 1. Create a virtual environment

``` bash
python -m venv .venv
```

### 2. Activate it (Command Prompt)

``` bat
.venv\\Scripts\\activate.bat
```

### 3. Install dependencies

``` bash
python -m pip install -r requirements.txt
```

### 4. Start the API

``` bash
python -m uvicorn app.main:app --reload
```

The API will run at:

`http://127.0.0.1:8000`

## API documentation

Open Swagger UI in your browser:

`http://127.0.0.1:8000/docs`

Use the interactive documentation to register, log in, authorize, and
test the endpoints.

## API endpoints

### Authentication

### Authentication Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/signup` | Register a new user account |
| POST | `/auth/login` | Authenticate a user and receive a JWT access token |
| GET | `/auth/me` | Retrieve the currently authenticated user's details |

### Expenses Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/expenses` | Create a new expense |
| GET | `/expenses` | Retrieve expenses with filtering and pagination |
| GET | `/expenses/{expense_id}` | Retrieve a specific expense |
| PATCH | `/expenses/{expense_id}` | Update an existing expense |
| DELETE | `/expenses/{expense_id}` | Delete an expense |
| GET | `/expenses/summary` | Generate a monthly expense summary |

#### Query Parameters

The `GET /expenses` endpoint supports the following query parameters:

| Parameter | Description |
|-----------|-------------|
| `category` | Filter expenses by category |
| `start_date` | Filter expenses from a specific date |
| `end_date` | Filter expenses up to a specific date |
| `search` | Search expenses by title or notes |
| `page` | Specify the page number |
| `page_size` | Specify the number of records per page |

## Run tests

``` bash
pytest
```

## Docker

Build the image:

``` bash
docker build -t expense-tracker-api .
```

Run the container:

``` bash
docker run -p 8000:8000 expense-tracker-api
```

## Configuration and security

The application uses environment-based settings for values such as
`SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES`, and `DATABASE_URL`.

For deployment, set a strong, unique secret key and configure a
persistent database. Do not commit real secrets, access tokens, or
passwords to GitHub.

## Possible future improvements

-   Add a frontend dashboard
-   Add charts for expense analysis
-   Add budgets and recurring expenses
-   Add database migrations with Alembic
-   Deploy the API to a cloud platform

## Author

Developed as a Python backend development project to practise REST API
development, authentication, database operations, and input validation.
