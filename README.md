# FastAPI Bank Challenge

Asynchronous banking API built with FastAPI for account registration, JWT authentication, transaction processing, and statement retrieval.

## Key Features

- **JWT Authentication** — Login returns access and refresh tokens with issuer/audience claims
- **Layered Architecture** — Controllers, services, models, schemas, views, and dependencies are clearly separated
- **Bank Transactions** — Supports deposits and withdrawals with positive-value validation
- **Balance Protection** — Withdrawals fail when the account balance is insufficient
- **Middleware Stack** — Request logging with unique IDs, security headers, and CORS
- **Alembic Migrations** — Version-controlled schema evolution in `migrations/`
- **OpenAPI Docs** — Interactive docs available at `/docs` and `/redoc`

## Architecture

Clean layered structure with clear separation of concerns:

- **Controllers** (`src/controllers/`) — HTTP endpoints orchestrating application use-cases
- **Services** (`src/services/`) — Business logic; raise domain exceptions (protocol-agnostic)
- **Exceptions** (`src/exceptions.py`) — Domain-level exceptions: `NotFoundError`, `ForbiddenError`, `ConflictError`, `UnauthorizedError`
- **Middleware** (`src/middleware.py`) — Request logging with unique IDs, security headers, CORS
- **Observability** (`src/observability.py`) — Structured logs and global exception handlers
- **Models** (`src/models/`) — SQLAlchemy Core table definitions
- **Schemas** (`src/schemas/`) — Pydantic input contracts
- **Views** (`src/views/`) — Output contracts
- **Dependencies** (`src/dependencies.py`) — Reusable auth/authz logic
- **Utils** (`src/utils/`) — JWT and password utilities
- **Config** (`src/config.py`) — Environment-based settings with production safety checks
- **Migrations** (`migrations/`) — Alembic version-controlled schema evolution

## Requirements

- Python `>=3.14`
- Poetry `>=2.x`

## Environment Configuration

Settings are read from environment variables with optional `.env` support.

| Variable | Default | Description |
|---|---|---|
| `APP_ENV` | `development` | Runtime environment (`development`, `test`, `production`) |
| `DATABASE_URL` | `sqlite+aiosqlite:///./bank.db` | Database connection string |
| `JWT_SECRET_KEY` | development fallback | JWT signing secret |
| `JWT_SECRET_KEY_FALLBACKS` | `[]` | Previous signing secrets for key rotation fallback |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `JWT_ISSUER` | `fastapi-bankchallenge` | JWT issuer claim |
| `JWT_AUDIENCE` | `fastapi-bankchallenge-api` | JWT audience claim |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Access token expiration in minutes |
| `REFRESH_TOKEN_EXPIRE_MINUTES` | `10080` | Refresh token expiration in minutes |

> In `APP_ENV=production`, startup fails if `JWT_SECRET_KEY` is left with the default insecure value.

## Project Structure

```text
src/
	config.py
	database.py
	dependencies.py
	exceptions.py
	main.py
	middleware.py
	controllers/
		auth.py
		transaction.py
	models/
		account.py
		enums.py
		transaction.py
	schemas/
		auth.py
		transaction.py
	services/
		account.py
		transaction.py
	utils/
		auth.py
	views/
		account.py
		auth.py
		transaction.py
migrations/
	env.py
	versions/
tests/
	test_api.py
```

## Running Locally

1. Install dependencies:

```zsh
poetry lock
poetry install
```

2. Run the API:

```zsh
poetry run uvicorn src.main:app --reload
```

3. Open the interactive API docs:

- Swagger: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Quick cURL Flow

### Register an account

```zsh
curl -X POST http://127.0.0.1:8000/auth/register \
	-H 'Content-Type: application/json' \
	-d '{
		"owner_name": "Maria Souza",
		"email": "maria@example.com",
		"password": "secret123"
	}'
```

### Login and receive a token

```zsh
curl -X POST http://127.0.0.1:8000/auth/login \
	-H 'Content-Type: application/json' \
	-d '{
		"email": "maria@example.com",
		"password": "secret123"
	}'
```

### Create a deposit

```zsh
curl -X POST http://127.0.0.1:8000/transactions \
	-H 'Content-Type: application/json' \
	-H 'Authorization: Bearer <TOKEN>' \
	-d '{
		"transaction_type": "deposit",
		"amount": "250.00",
		"description": "Initial deposit"
	}'
```

### Retrieve the statement

```zsh
curl http://127.0.0.1:8000/transactions/statement \
	-H 'Authorization: Bearer <TOKEN>'
```

## Exception Handling & Error Translation

The architecture separates domain logic from HTTP concerns:

- **Services** raise domain exceptions such as `ConflictError` and `UnauthorizedError`
- **Global handlers** translate domain and validation exceptions into HTTP responses
- **Dependencies** handle authentication-specific `401` responses for invalid or missing tokens

This keeps services framework-agnostic and easier to test in isolation.

## Middleware Stack

The application includes a middleware stack inspired by the reference project:

1. **RequestLoggerMiddleware** — Logs requests and responses with latency and `X-Request-ID`
2. **SecurityHeadersMiddleware** — Adds security headers such as `X-Frame-Options`, CSP, and `Referrer-Policy`
3. **CORSMiddleware** — Allows configured local origins and exposes `X-Request-ID`

## Database Migrations

This project uses **Alembic** for schema evolution:

```zsh
poetry run alembic upgrade head
poetry run alembic current
poetry run alembic downgrade -1
```

The initial migration creates the `accounts` and `transactions` tables with constraints and indexes.

## Tests

Run the test suite with:

```zsh
poetry run pytest -v
```

Test layout:

- `tests/unit/` — Unit tests for services and auth utilities
- `tests/integration/` — Endpoint/integration tests for auth, authorization, validation and full flow
