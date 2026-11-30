# Style, Layout & Project Workflow

Sources: PEP 8, PEP 20, Google Python Style Guide, PyPA packaging guides, uv docs.

## 1. Style (PEP 8, enforced by Ruff)

Let `ruff format` own whitespace and line breaks; do not hand-format. Review for what a formatter cannot fix:

| Topic | Rule |
|---|---|
| Line length | The project's setting (88 Ruff default; 100–120 common). Docstrings and comments stay short. |
| Imports | Top of file, three groups (stdlib, third-party, local), absolute imports, no `from x import *`. Ruff `I` sorts them. |
| Line breaks | Implicit continuation inside brackets, never backslashes. One statement per line. |
| Comparisons | `is None` / `is not None`; `if items:` for emptiness; never `== True`. |
| Strings | f-strings for formatting; `%`-style only in `logging` calls (lazy formatting). |

## 2. Naming

| Kind | Style | Example |
|---|---|---|
| Package, module | `lowercase`, underscores if needed | `billing`, `invoice_store.py` |
| Class, exception, type alias | `CapWords`; acronyms upper-case | `HTTPClient`, `InvoiceNotFound` |
| Function, method, variable | `snake_case` | `load_invoice`, `retry_count` |
| Constant | `UPPER_SNAKE` at module level | `MAX_RETRIES` |
| Type parameter | Short `CapWords` | `T`, `KeyT` |
| Internal | Leading underscore | `_parse_row` |
| Clash with keyword | Trailing underscore | `class_`, `type_` |

Name by meaning, not type (`users`, not `user_list`). Booleans read as predicates (`is_active`, `has_access`).

## 3. Docstrings

- Google style (or the project's existing style). Every public module, class and function.
- Types live in the signature, not repeated in the docstring.
- Describe behaviour, raised exceptions and non-obvious constraints, not the implementation.

```python
def charge(invoice: Invoice, *, idempotency_key: str) -> Receipt:
    """Charge the invoice once per idempotency key.

    Raises:
        PaymentDeclined: The provider refused the charge.
    """
```

## 4. Project Layout

Pick by what the code is, not by habit.

| Kind | Layout |
|---|---|
| One-file tool or script | `tool.py` + inline script metadata (`# /// script` block) run by `uv run tool.py` |
| Library or service | `src/<package>/` + `tests/` + `pyproject.toml` (src layout stops tests importing the working tree by accident) |
| Larger service | Group by feature inside the package, not by technical layer across the whole repo |

```
pyproject.toml
uv.lock
README.md
src/
  shop/
    __init__.py
    main.py            # wiring: settings, app factory, startup/shutdown
    settings.py        # pydantic-settings
    orders/            # one feature: api.py, service.py, repository.py, models.py, schemas.py
    payments/
tests/
  conftest.py
  orders/test_service.py
migrations/            # Alembic
```

Rules: a feature folder may import from shared modules, not from another feature's internals. Keep `__init__.py` light (no import-time side effects, no heavy re-exports).

## 5. uv Workflow

| Task | Command |
|---|---|
| New project | `uv init --package <name>` (src layout) |
| Pin interpreter | `uv python pin 3.13` (writes `.python-version`) |
| Add dependency | `uv add httpx`; dev only: `uv add --dev pytest ruff pyright` |
| Sync environment | `uv sync` (CI: `uv sync --locked` fails if the lockfile is stale) |
| Run anything | `uv run pytest`, `uv run python -m shop` |
| One-off tool | `uvx ruff check .` |
| Upgrade | `uv lock --upgrade-package <name>`; review the lockfile diff |

Commit `uv.lock` for applications. Never `pip install` into the system interpreter; never `sudo pip`.

When the project uses Poetry, PDM, Hatch or plain `pip` + `requirements.txt`, keep it. Do not migrate unasked.

## 6. Configuration in One Place

All tool config goes in `pyproject.toml` (`[tool.ruff]`, `[tool.pyright]`, `[tool.pytest.ini_options]`, `[tool.coverage]`). Avoid scattered `setup.cfg`, `.flake8`, `mypy.ini`, `pytest.ini` in new projects. Use `[dependency-groups]` for dev and test tools.
