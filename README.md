# Notes Vault API

A REST API for creating, viewing, updating, and deleting personal notes, with JWT authentication and per-user data isolation. Built with FastAPI, SQLAlchemy 2.0, and SQLite.

---

## Tech Choices

**FastAPI** — Automatic OpenAPI/Swagger docs at `/docs`, native async support, and first-class OAuth2 Bearer token integration. The `/docs` UI includes a built-in Authorize button for testing protected endpoints without an external client.

**SQLAlchemy 2.0 (async)** — `select()` style ORM with full type safety. `aiosqlite` provides the async SQLite driver.

**SQLite** — Zero external dependencies; runs with a single command. Swappable to PostgreSQL by changing `DATABASE_URL` — no other code changes required.

**python-jose** — JWT encode/decode. Tokens are signed HS256 and include `exp` to prevent indefinite validity.

**bcrypt** — Industry-standard password hashing. Plain-text passwords are never stored or logged.

**Pydantic v2** — Request validation and response serialization. Invalid payloads are rejected before reaching service logic.

**UUID primary keys** — All resources use UUIDs to avoid ID enumeration.

**Layered architecture** — Routes are thin (receive, delegate, serialize). All business logic lives in `services/`. Each layer is independently testable.

---

## Prerequisites

- **Python 3.12+** (3.12, 3.13, or 3.14)
- No other external dependencies required (SQLite is bundled with Python)

---

## How to Run

```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the server
cd src && uvicorn main:app --reload
```

API available at `http://localhost:8000`.
Interactive docs at `http://localhost:8000/docs`.

---

## How to Run Tests

```bash
pytest
```

Tests use an in-memory SQLite database — no setup required. Each test gets a clean database via fixture rollback.

---

## Quick Start

Full API reference is available interactively at `/docs` (Swagger UI). Below is the minimal flow to get started from the terminal.

### 1. Register

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "you@example.com", "password": "yourpassword"}'
```

### 2. Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -d "username=you@example.com&password=yourpassword"
```

> The login endpoint uses OAuth2 form data — `username` and `password` as
> form fields, not JSON. The `username` field accepts your email address.
> In the Swagger UI at `/docs`, click **Authorize** and enter your email
> and password directly — no need to copy tokens manually.

### 3. Use the token

All note endpoints require `Authorization: Bearer <token>`. Example:

```bash
curl -X POST http://localhost:8000/api/v1/notes/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"content": "Buy milk", "title": "Grocery list"}'
```

See `/docs` for the complete endpoint reference including list, get, update, and delete.

---

## Error Responses

All errors return a consistent shape:

```json
{ "detail": "Note not found" }
```

| Scenario | Status |
|---|---|
| Missing or invalid Bearer token | `401` |
| Note belongs to another user | `403` |
| Resource not found | `404` |
| Validation failure | `422` |

---

## Assumptions and Tradeoffs

**SQLite over PostgreSQL** — Removes all external dependencies. The only tradeoff is write concurrency; SQLite serializes writes. Switching to PostgreSQL requires only a `DATABASE_URL` change.

**No refresh tokens** — A single 24-hour access token keeps the auth implementation clean. Refresh tokens would require a token storage layer and rotation logic — a reasonable next step for a production service.

**`username` field on login** — The OAuth2 spec requires a field named `username` on the login form. This API uses email as the identifier; the distinction is documented in the `/docs` endpoint description and this README.

**Ownership returns 403, not 404** — Accessing another user's note returns `403 Forbidden`. Returning `404` to obscure resource existence is a valid alternative for higher-security contexts and worth discussing.

**`SECRET_KEY` is hardcoded for development** — In a real deployment this must come from an environment variable. The location in `src/auth/security.py` is clearly marked.

**No Alembic** — Schema is created via `Base.metadata.create_all` on startup. A production service would use Alembic for versioned, reversible migrations.

---

## Future Improvements

- PostgreSQL + Alembic migrations
- Refresh token rotation
- Full note version history via a `NoteVersion` table
- `GET /api/v1/notes?search=term` full-text search
- Pagination (`limit` / `offset`) on the list endpoint
- Rate limiting

