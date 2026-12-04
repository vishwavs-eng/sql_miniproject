# Customer Management API

A single Python + SQL project combining both Week 2 Day 5 PDFs.

## Features

- FastAPI application and `/health` endpoint
- PostgreSQL database with SQLAlchemy ORM
- Alembic migration for `customers` and `webhook_events`
- Pydantic request/response validation
- API-key authentication for every `/customers` endpoint
- Customer create, list, get, update and delete endpoints
- Pagination (`page`, `per_page`) and name search (`name`)
- Unique, indexed customer email
- HMAC-SHA256 signed webhook receiver
- Background persistence of accepted webhook events
- pytest integration tests using FastAPI `TestClient`
- Coverage reporting and GitHub Actions PostgreSQL service

## 1. Requirements

- Python 3.10+
- PostgreSQL 14+ (PostgreSQL 16 is used in CI)
- Git

## 2. Create and activate a virtual environment

### Windows PowerShell

```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
```

If PowerShell blocks activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

## 4. Configure PostgreSQL

Create two databases in PostgreSQL (pgAdmin Query Tool or `psql`):

```sql
CREATE DATABASE customer_management;
CREATE DATABASE customer_management_test;
```

Copy `.env.example` to `.env` and set your own secrets:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/customer_management
API_KEY=your-long-random-api-key
WEBHOOK_SECRET=your-long-random-webhook-secret
```

Do not commit `.env`. The local test suite uses a fresh temporary SQLite database by default. To run tests against the separate PostgreSQL test database, add this to `.env` or your shell environment:

```env
TEST_DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/customer_management_test
```

Never point `TEST_DATABASE_URL` at your production/application database: the test fixture creates and drops tables.

## 5. Apply the database migration

```powershell
alembic upgrade head
```

The migration creates:
- `customers`: id, name, email, phone, city, created_at
- unique index on `customers.email`
- `webhook_events`: id, payload, received_at

To check the migration:

```powershell
alembic current
```

Useful SQL is in `sql/queries.sql`.

## 6. Start the API

```powershell
uvicorn src.main:app --reload
```

Open:
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Health: http://127.0.0.1:8000/health

## 7. API endpoints

All `/customers` endpoints require the `X-API-Key` header. The webhook uses its own `X-Signature` HMAC header.

| Method | Endpoint | Purpose | Success |
|---|---|---|---|
| GET | `/health` | Health check | 200 |
| POST | `/customers` | Create customer | 201 |
| GET | `/customers?page=1&per_page=10` | List customers | 200 |
| GET | `/customers?name=alex` | Search by name | 200 |
| GET | `/customers/{id}` | Get customer | 200 |
| PUT | `/customers/{id}` | Update supplied fields | 200 |
| DELETE | `/customers/{id}` | Delete customer | 204 |
| POST | `/webhooks/customer-events` | Verify and accept event | 200 |

Expected errors:
- 401: missing/invalid API key or webhook signature
- 404: customer ID does not exist
- 409: duplicate customer email
- 422: invalid request body or query parameters

### Example customer request

```powershell
$headers = @{
  "X-API-Key" = "your-long-random-api-key"
  "Content-Type" = "application/json"
}
$body = @{
  name = "Alex Johnson"
  email = "alex@example.com"
  phone = "123456789"
  city = "Rotterdam"
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/customers -Headers $headers -Body $body
```

## 8. Test the webhook

Keep the API running in one terminal. In another terminal:

```powershell
python scripts/send_webhook.py
```

The script sends:
- a valid signed request, expected `200 {"status":"accepted"}`
- a tampered request, expected `401 {"detail":"Invalid signature"}`

The server stores valid event payloads in `webhook_events` using a background task.

Signature format:

```text
sha256=<lowercase-hex-HMAC-SHA256>
```

The HMAC is calculated over the exact raw HTTP request body bytes. Even a whitespace change invalidates the signature.

## 9. Run integration tests and coverage

```powershell
pytest
pytest --cov=src --cov-report=term-missing
```

For an HTML report:

```powershell
pytest --cov=src --cov-report=html
```

Open `htmlcov/index.html` in a browser.

Tests cover health, customer CRUD, authentication, pagination, name search, duplicate emails, missing IDs, invalid input, and valid/tampered/missing webhook signatures. Tests use an isolated test database; configure `TEST_DATABASE_URL` to use PostgreSQL.

## 10. Git workflow and pull request

```powershell
git init
git checkout -b feature/customer-api
git add .
git commit -m "Build customer management API with signed webhooks"
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin feature/customer-api
```

Create a Pull Request from `feature/customer-api` to `main`. Review the GitHub Actions test result and merge only after it passes.

## 11. Five-minute demo outline

1. **0:00–0:45** — Show project structure, `.env.example`, PostgreSQL and Alembic migration.
2. **0:45–2:15** — Open Swagger and demonstrate create, list/pagination, search, get, update and delete.
3. **2:15–3:15** — Demonstrate API key failure, duplicate email (409), unknown ID (404), and invalid payload (422).
4. **3:15–4:15** — Run the webhook script: valid signature accepted, tampered payload rejected; show saved event row.
5. **4:15–5:00** — Run pytest coverage and show the GitHub Actions workflow.

## Notes

- The application database is PostgreSQL. SQLite is only the convenient default for isolated local tests.
- `GET /health` is intentionally public; all customer CRUD routes require the API key.
- The webhook is authenticated by HMAC-SHA256 rather than the customer API key.
- The webhook receiver returns after scheduling background work; the event persistence runs separately.
