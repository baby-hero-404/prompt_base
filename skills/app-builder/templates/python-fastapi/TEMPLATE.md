---
name: python-fastapi
description: FastAPI REST API template principles. SQLAlchemy, Pydantic, Alembic.
---

# FastAPI API Template

## Tech Stack

| Component | Technology |
|-----------|------------|
| Framework | FastAPI |
| Language | Python 3.13+ |
| ORM | SQLAlchemy 2.0 |
| Validation | Pydantic v2 |
| Migrations | Alembic |
| Auth | JWT (PyJWT) + Argon2id (argon2-cffi) |

---

## Directory Structure

```
project-name/
├── alembic/             # Migrations
├── src/app/
│   ├── main.py          # FastAPI app + lifespan (engine, clients)
│   ├── config.py        # pydantic-settings
│   ├── database.py      # DB connection
│   ├── models/          # SQLAlchemy models
│   ├── schemas/         # Pydantic schemas
│   ├── routers/         # API routes
│   ├── services/        # Business logic
│   ├── dependencies/    # DI
│   └── utils/
├── tests/
├── .env.example
├── pyproject.toml       # deps + ruff, pyright, pytest config
└── uv.lock
```

---

## Key Concepts

| Concept | Description |
|---------|-------------|
| Async | async/await throughout |
| Dependency Injection | FastAPI Depends |
| Pydantic v2 | Validation + serialization |
| SQLAlchemy 2.0 | Async sessions |

---

## API Structure

| Layer | Responsibility |
|-------|---------------|
| Routers | HTTP handling |
| Dependencies | Auth, validation |
| Services | Business logic |
| Models | Database entities |
| Schemas | Request/response |

---

## Setup Steps

1. `uv init --package app` (or start from the python-best-practices `pyproject.toml` template)
2. `uv add "fastapi[standard]" "sqlalchemy[asyncio]" asyncpg alembic pydantic-settings pyjwt argon2-cffi`
3. `uv add --dev pytest pytest-asyncio httpx ruff pyright`
4. Create `.env` from `.env.example` (never commit `.env`)
5. `uv run alembic upgrade head`
6. `uv run fastapi dev src/app/main.py`

---

## Best Practices

- Async everywhere; no blocking calls inside `async def`
- Pydantic v2 at the edges only; services stay framework-free
- SQLAlchemy 2.0 async sessions, one per request; explicit relationship loading
- Alembic for migrations
- pytest-asyncio + `httpx.AsyncClient` for tests
- Full rules: python-best-practices skill
