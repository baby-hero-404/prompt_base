# Typing, Data Models & Architecture

Sources: typing.python.org best practices, PEP 604 / 695 / 696, Pydantic v2 docs, FastAPI docs.

## 1. Typing Rules

- Annotate every public function, method and module-level constant whose type is not obvious. Let the checker infer locals.
- Accept the widest type you need, return the narrowest you have:

```python
from collections.abc import Iterable, Mapping, Sequence

def total(prices: Iterable[Decimal]) -> Decimal: ...
def index_by_id(users: Sequence[User]) -> dict[UserId, User]: ...
```

- `object` when any value is fine and you do not use its attributes; `Any` only at a genuinely untyped boundary, never in a public signature.
- Narrow with `isinstance`, `match`, or `TypeIs` / `TypeGuard` instead of `cast`. Every `cast` and `# type: ignore[code]` gets a reason.

| Old | Modern |
|---|---|
| `Optional[X]`, `Union[A, B]` | `X \| None`, `A \| B` |
| `List[int]`, `Dict[str, int]` | `list[int]`, `dict[str, int]` |
| `T = TypeVar("T")` + `Generic[T]` | `class Box[T]:` / `def first[T](xs: Sequence[T]) -> T:` (3.12) |
| `UserId = int` (plain alias) | `type UserId = int` (3.12); `NewType` when mixing must be an error |
| `-> "Node"` in a class | `-> Self` |
| `typing.Callable` | `collections.abc.Callable[[int], str]` |

Use `TypedDict` for dict-shaped JSON you do not own, `Literal` / `StrEnum` for closed sets of values, `Final` for constants, `@override` on overriding methods.

## 2. Choosing a Data Container

| Need | Use |
|---|---|
| Internal value object, no validation | `@dataclass(slots=True, frozen=True)` |
| Mutable internal record | `@dataclass(slots=True)` |
| Untrusted input or output (HTTP, files, env, queues) | Pydantic v2 `BaseModel` |
| Settings from environment | `pydantic_settings.BaseSettings` |
| Tiny fixed tuple | `NamedTuple` |

Validate once at the edge, convert to domain objects, and keep Pydantic out of the domain core when the core must stay framework-free. Pydantic v2 API: `model_validate`, `model_dump`, `model_config = ConfigDict(...)`, `field_validator`; never the v1 `parse_obj` / `dict()` / `class Config`.

## 3. Interfaces with Protocol

```python
from typing import Protocol

class Clock(Protocol):
    def now(self) -> datetime: ...

def is_expired(token: Token, clock: Clock) -> bool:
    return token.expires_at <= clock.now()
```

Define the `Protocol` next to the code that consumes it, with only the methods it calls. Use `abc.ABC` only when you must share implementation or enforce registration.

## 4. Structure and Dependency Injection

- **Composition over inheritance.** Inherit for true "is-a" with shared behaviour; otherwise hold a collaborator.
- **Inject dependencies** through constructors or parameters. No clients, sessions or settings created at import time; no hidden global singletons.
- **Composition root:** wire everything in one place (`main.py`, app factory, FastAPI `lifespan` + `Depends`).
- **Layers when they pay off:** `api` (HTTP, validation, status codes) -> `service` (use cases, transactions) -> `repository` (queries). Services do not import FastAPI or Django request objects.
- **YAGNI:** no repository interface, factory or plugin system until a second implementation or a test seam needs it.

## 5. Framework Choice

| Goal | Choose | Why |
|---|---|---|
| JSON API, microservice, ML model serving | FastAPI | Async, typed, Pydantic v2, OpenAPI |
| Full-stack app, admin, CMS, auth out of the box | Django (+ DRF or Django Ninja for APIs) | Batteries included, mature ORM and admin |
| Small sync app or existing Flask code | Flask | Minimal; add Pydantic for validation |
| Command-line tool | Typer or argparse | Typer for rich CLIs; argparse to stay stdlib-only |

Async in Django: supported for views and parts of the ORM, but many third-party apps are still sync; do not mix without `sync_to_async` / `async_to_sync`.

## 6. Background Work

| Need | Choose |
|---|---|
| Quick post-response work in the same process | FastAPI `BackgroundTasks` (lost on crash) |
| Durable jobs, retries, schedules | Celery (Redis/RabbitMQ), or Dramatiq for a smaller API |
| Async-native job queue | ARQ (Redis) |
| Simple Redis queue for sync code | RQ |

Jobs must be idempotent: they can run twice after a retry or redeploy.

## 7. Async Library Map

| Need | Async library |
|---|---|
| HTTP client | `httpx.AsyncClient` (reuse one client) |
| PostgreSQL | `asyncpg`, `psycopg` 3 (async), SQLAlchemy 2.0 async engine |
| Redis | `redis.asyncio` |
| Files | `anyio` / `aiofiles`, or `asyncio.to_thread` for occasional I/O |
