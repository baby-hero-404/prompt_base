# Errors, Logging, Async & Performance

Sources: Python docs (exceptions, logging HOWTO, asyncio tasks), Google Python Style Guide.

## 1. Exception Design

```python
class AppError(Exception):
    """Base for errors this package raises on purpose."""

class NotFound(AppError):
    def __init__(self, kind: str, key: object) -> None:
        super().__init__(f"{kind} {key!r} not found")
        self.kind, self.key = kind, key

def load_user(user_id: int) -> User:
    try:
        row = repo.get(user_id)
    except LookupError as err:
        raise NotFound("user", user_id) from err
    return User.from_row(row)
```

| Do | Don't |
|---|---|
| Catch the narrowest type around the one call that fails | Wrap 30 lines in one `try` |
| `raise X from err` when translating | `raise X` inside `except` (loses the cause, Ruff B904) |
| Let unexpected errors reach the top-level handler | `except Exception: pass` or `return None` on failure |
| `contextlib.suppress(FileNotFoundError)` for intended ignores | Silent bare `except:` (also traps `KeyboardInterrupt`) |
| `ExceptionGroup` / `except*` for several concurrent failures | Keep only the first error of a batch |
| `assert` only for internal invariants | `assert` for input validation (stripped by `-O`) |

At the edge (HTTP handler, CLI `main`, job runner) map `AppError` subclasses to status codes or exit codes and log unexpected ones with `logger.exception`. Clients get a stable error code and message, never a traceback.

## 2. Logging

```python
import logging

logger = logging.getLogger(__name__)

def charge(invoice_id: str) -> None:
    logger.info("charging invoice", extra={"invoice_id": invoice_id})
```

- One `getLogger(__name__)` per module. Configure handlers and levels once, in the entry point (`logging.config.dictConfig`), never in libraries.
- Lazy formatting: `logger.info("user %s", user_id)`, not f-strings, for hot paths.
- `logger.exception(...)` inside `except` records the traceback. Log or raise, not both.
- Levels: `DEBUG` internals, `INFO` business events, `WARNING` recoverable oddities, `ERROR` failed operation, `CRITICAL` service unusable.
- Services: JSON logs (structlog, or `python-json-logger`) with a request/correlation ID from a `contextvars.ContextVar` (works across `await`).
- Never log secrets, tokens, passwords, full card numbers or raw personal data.

## 3. asyncio

Rule: async is for I/O-bound concurrency. CPU-bound work goes to a process pool or a worker.

```python
import asyncio

async def fetch_all(urls: list[str], client: httpx.AsyncClient) -> list[bytes]:
    limit = asyncio.Semaphore(10)

    async def fetch(url: str) -> bytes:
        async with limit:
            async with asyncio.timeout(5):
                resp = await client.get(url)
                resp.raise_for_status()
                return resp.content

    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(fetch(u)) for u in urls]
    return [t.result() for t in tasks]
```

| Need | Use |
|---|---|
| Run several awaitables, cancel all on first failure | `asyncio.TaskGroup` (3.11+) |
| Collect results and failures independently | `asyncio.gather(..., return_exceptions=True)` |
| Deadline | `asyncio.timeout(seconds)` (3.11+) |
| Bound concurrency | `asyncio.Semaphore` |
| Call blocking code | `await asyncio.to_thread(fn, *args)` |
| CPU-heavy work | `loop.run_in_executor(ProcessPoolExecutor(), fn, arg)` |
| Long-lived background task | Keep a reference; cancel and await it on shutdown |

- Never call blocking functions (`time.sleep`, `requests`, sync DB drivers) inside `async def`.
- Do not swallow `asyncio.CancelledError`; re-raise it after cleanup.
- Create clients (`httpx.AsyncClient`, DB engine) once at startup (FastAPI `lifespan`) and close them on shutdown.
- Do not mix event-loop libraries; use anyio when the code must run on asyncio and trio.

## 4. Threads and Processes

| Workload | Tool |
|---|---|
| Many blocking I/O calls, sync code | `concurrent.futures.ThreadPoolExecutor` |
| CPU-bound pure Python | `ProcessPoolExecutor` (or a free-threaded 3.13+ build, if the project opts in) |
| Shared mutable state between threads | `threading.Lock`, `queue.Queue`; prefer passing messages |

## 5. Performance

Measure first: `python -m cProfile -s cumtime app.py`, `python -m timeit`, `py-spy top --pid <pid>`, `tracemalloc` for memory.

| Hot spot | Fix |
|---|---|
| `x in some_list` inside a loop | Build a `set` / `dict` once |
| String concatenation in a loop | `"".join(parts)` |
| Materialising huge lists | Generator expressions, `itertools`, streaming reads |
| Repeated expensive pure function | `functools.cache` (bounded: `lru_cache(maxsize=...)`) |
| Attribute-heavy small objects | `@dataclass(slots=True)` |
| Numeric loops | NumPy / pandas vectorisation (see `data-science.md` in this folder) |
| Many DB round-trips | Batch queries, eager loading, bulk inserts |
