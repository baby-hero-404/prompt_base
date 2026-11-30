---
name: python-best-practices
description: "Use when writing, refactoring, or reviewing Python code: typing, error handling, asyncio, FastAPI/Django services, SQLAlchemy, pytest, packaging with uv and pyproject.toml, or pandas/NumPy data code. Triggers on python, pyproject, pydantic, fastapi, django, asyncio, sqlalchemy, ruff, pandas."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
reviewed: 2026-12-01
references: [style-and-structure.md, typing-and-architecture.md, errors-logging-and-async.md, security-and-database.md, testing-and-tooling.md, data-science.md]
---

# Python Best Practices

> **Philosophy:** Explicit over implicit, simple over clever. Types at every boundary, validation only at the edges, errors that keep their cause. The project's own config beats this skill's defaults.

---

## Step 0: Read the project first (MANDATORY)

1. Read `pyproject.toml`: `requires-python`, dependencies, `[tool.ruff]`, `[tool.pyright]` / `[tool.mypy]` / `[tool.ty]`, `[tool.pytest.ini_options]`. Also check `.python-version`, the lockfile (`uv.lock`, `poetry.lock`, `requirements*.txt`), `Makefile`, CI config.
2. Use the project's own commands (`make test`, `uv run pytest`, `tox`...). Do not switch its package manager, type checker or formatter.
3. Follow the existing layout, framework, ORM and logging choices. The defaults below apply to new code or when there is no convention.
4. Write only syntax the declared `requires-python` supports. If it is below 3.10, say so and ask before using newer idioms.
5. Ask before adding a dependency; pin it, install into the project's environment, never globally.

## NEVER Do (Python Footguns)

Ruff rule codes in brackets: enable them so the machine catches what review misses.

1. **Mutable default argument** `def f(items=[])`. Use `items: list[T] | None = None`. [B006]
2. **Swallow exceptions**: bare `except:`, `except Exception: pass`, or re-raise that drops the cause. Catch specific types; `raise AppError(...) from err`. [E722, BLE001, S110, B904]
3. **Block the event loop** in `async def` with `requests`, `time.sleep`, a sync DB driver or large file I/O. Use async libraries or `asyncio.to_thread`. [ASYNC]
4. **Fire-and-forget tasks**: `asyncio.create_task(...)` without keeping a reference (the task can be garbage-collected). Use `asyncio.TaskGroup`. [RUF006]
5. **Dangerous sinks on outside data**: `eval`/`exec`, `pickle.loads`, `yaml.load`, `subprocess(..., shell=True)`, SQL built with f-strings or `+`. [S]
6. **Weak secrets**: `random` for tokens, `==` to compare secrets, MD5/SHA for passwords. Use `secrets`, `secrets.compare_digest`, Argon2id. [S311, S324]
7. **Leak resources**: files, sockets, sessions, locks opened without `with` / `async with`. [SIM115]
8. **Naive datetimes**: `datetime.now()` / `datetime.utcnow()`. Use `datetime.now(UTC)` and store UTC. [DTZ]
9. **Hidden N+1 queries**: lazy-loading relationships in a loop or in async code. Use `selectinload` / `joinedload`, or `lazy="raise"` to fail loudly.
10. **Late-binding closures** in loops (`lambda: i` sees the last `i`). Bind with a default argument or `functools.partial`. [B023]
11. **`print` for diagnostics, or log-and-raise at every layer.** Use `logging.getLogger(__name__)`; log once, at the boundary. [T201]
12. **Outdated typing or `Any` in public APIs**: `Optional`, `List`, `Dict` from `typing`; `Any` where `object`, a `Protocol` or a generic fits. [UP006, UP007, ANN401]

## Errors

1. **Specific exceptions only.** Catch what you can handle; let the rest propagate.
2. **Keep the cause:** `raise UserNotFound(user_id) from err`. Use `from None` only to hide an irrelevant internal detail on purpose.
3. **One hierarchy per package:** `class AppError(Exception)` with subclasses callers branch on; carry data as attributes, not in the message string.
4. **Handle once:** either log or raise, not both. Translate to HTTP status / exit code at the edge; never leak tracebacks to clients.
5. **EAFP where it avoids a race** (`try: d[k]` / `except KeyError`), but keep the `try` block to the one line that can fail.

## Selective Loading Rule

| Task | Load |
|---|---|
| PEP 8 naming/imports, project layout, uv workflow, packaging | `references/style-and-structure.md` |
| Type hints, dataclasses, `Protocol`, Pydantic models, DI, framework choice | `references/typing-and-architecture.md` |
| Exceptions, logging, asyncio, concurrency limits, profiling, performance | `references/errors-logging-and-async.md` |
| Auth, passwords, secrets, input/file safety, SQLAlchemy, Alembic, transactions | `references/security-and-database.md` |
| pytest structure, fixtures, mocking, async tests, Ruff rules, type checkers | `references/testing-and-tooling.md` |
| NumPy, pandas, Polars, notebooks-to-modules, reproducibility | `references/data-science.md` |
| New project configuration | `templates/pyproject.toml` |

## Modern Python (code baseline 3.12+)

Use these directly when `requires-python` allows; do not write compatibility shims.
- Typing: `X | None`, `list[int]`, `dict[str, T]`; `type UserId = int`; generics `def first[T](xs: Sequence[T]) -> T`; `Self`; `@override`.
- Data: `@dataclass(slots=True, frozen=True)` for internal values; Pydantic v2 (`model_validate`, `model_dump`) only at I/O edges.
- Control flow: `match` for structural dispatch; early returns over nesting; comprehensions over accumulator loops; generators for large streams.
- Stdlib first: `pathlib`, `datetime.UTC`, `tomllib`, `itertools.batched`, `contextlib`, `functools.cache`, `enum.StrEnum`.
- Concurrency: `asyncio.TaskGroup`, `asyncio.timeout`, `except*` for exception groups.
- Newer features (3.13+ free-threading, 3.14 template strings and deferred annotations, 3.15 lazy imports): check the What's New page and `requires-python` before relying on them.

## Defaults for New Projects

| Concern | Default |
|---|---|
| Python | `requires-python = ">=3.13"` |
| Environment and lockfile | uv (`uv init`, `uv add`, `uv run`, commit `uv.lock`) |
| Layout | `src/<package>/` for libraries and services; a flat script is fine for one-file tools |
| Lint and format | Ruff (`ruff format`, `ruff check`) |
| Types | pyright in strict mode on new code; keep mypy or ty if the project already uses it |
| Tests | pytest; `pytest-asyncio` or anyio for async |
| Web API | FastAPI + Pydantic v2 + SQLAlchemy 2.0 async + Alembic |
| Config | `pydantic-settings`, read from environment; never commit `.env` |

Start from `templates/pyproject.toml`; trim what the project does not use.

## Design Quick Rules

1. Functions and plain modules first; a class when there is state plus behaviour to keep together.
2. Composition over inheritance; `Protocol` for "anything with `.read()`", not an abstract base class with one implementation.
3. Pass dependencies in (constructor or function argument); no module-level clients created at import time.
4. Thin routes/views/CLI handlers; business logic in plain functions or services that do not import the web framework.
5. Accept abstract types (`Iterable`, `Mapping`), return concrete ones (`list`, `dict`).

## Performance (measure first)

| Need | Method |
|---|---|
| Membership tests | `set` / `dict` (O(1)), not `list` (O(n)) |
| Building strings | `"".join(parts)`, not `+=` in a loop |
| Large data | Generators and iterators; stream instead of loading everything |
| Repeated pure calls | `functools.cache` / `lru_cache` |
| Diagnosis | `cProfile`, `timeit`, `py-spy` before changing code |

## Task Progress (validation loop)

- [ ] Step 0 done (Python version, toolchain, conventions)
- [ ] NEVER list checked against the diff
- [ ] Public functions fully typed; no new `Any`; Pydantic only at edges
- [ ] Errors specific, cause chained, handled once; logging not `print`
- [ ] Tests for success and failure paths, independent of order
- [ ] **Run** (project commands first): `ruff format .` -> `ruff check . --fix` -> `pyright` (or the project's checker) -> `pytest` -> fix -> repeat until clean

> Readability counts. Write for the person who has to debug it next year.
