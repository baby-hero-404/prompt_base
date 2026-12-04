# Testing & Tooling

Sources: pytest good integration practices, Ruff docs, pyright / mypy docs, Scientific Python Development Guide.

## 1. pytest Structure

- `tests/` mirrors the package (`tests/orders/test_service.py`). Shared fixtures in the nearest `conftest.py`.
- Name tests by behaviour: `test_charge_is_rejected_when_card_expired`.
- One behaviour per test, Arrange-Act-Assert:

```python
def test_total_applies_discount() -> None:
    cart = Cart(items=[Item(price=Decimal("100"))], discount=Decimal("0.1"))  # arrange

    total = cart.total()                                                        # act

    assert total == Decimal("90")                                               # assert
```

- Tests are independent: pass alone, in any order, in parallel (`pytest-xdist`). No shared mutable module state.
- Bug fix = failing regression test first, then the fix.
- Test success and failure paths; assert exceptions with `pytest.raises(NotFound, match="user")`.

## 2. Fixtures and Parametrize

```python
@pytest.fixture
def repo(tmp_path: Path) -> FileRepo:
    return FileRepo(tmp_path)

@pytest.mark.parametrize(
    ("raw", "expected"),
    [("1", 1), (" 2 ", 2), ("0x10", 16)],
    ids=["plain", "whitespace", "hex"],
)
def test_parse_int(raw: str, expected: int) -> None:
    assert parse_int(raw) == expected
```

- Default to function scope; widen (`module`, `session`) only for expensive, read-only resources.
- Fixtures that need cleanup use `yield`. Use built-ins: `tmp_path`, `monkeypatch`, `caplog`, `capsys`.
- Factories (a fixture returning a builder function) beat many near-duplicate fixtures.

## 3. Mocking at the Boundary

- Mock what you do not own and what is slow or non-deterministic: network, clock, randomness, external services. Do not mock your own domain logic.
- Prefer fakes injected through the constructor (an in-memory repository) over patching module internals.
- When patching, patch where the name is looked up, and use `autospec=True` / `create_autospec` so wrong signatures fail.
- `monkeypatch.setenv`, `monkeypatch.setattr` for environment and simple swaps; HTTP with `respx` (httpx) or `responses` (requests).
- Freeze time by injecting a clock, or use `time-machine` / `freezegun`.

## 4. Async and Web Tests

- `pytest-asyncio` with `asyncio_mode = "auto"` in config, or anyio's pytest plugin; pick one per project.
- FastAPI: `httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://test")`; override dependencies with `app.dependency_overrides`.
- Database tests: a real database (container or testcontainers) with each test in a rolled-back transaction; SQLite is not a faithful stand-in for PostgreSQL.

## 5. Coverage and Property Tests

- `pytest --cov=src --cov-branch --cov-report=term-missing`; treat uncovered failure branches as gaps, not the percentage as the goal.
- Hypothesis for parsers, serializers and invariants (`encode(decode(x)) == x`).

## 6. Ruff

```toml
[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = [
  "E", "W", "F",   # pycodestyle, pyflakes
  "I",             # import sorting
  "B",             # bugbear: mutable defaults, loop closures, raise-from
  "UP",            # pyupgrade: modern syntax for requires-python
  "C4", "SIM",     # comprehensions, simplifications
  "S",             # security (Bandit)
  "ASYNC",         # blocking calls in async code
  "DTZ",           # naive datetimes
  "BLE", "T20",    # blind except, print
  "RUF",           # Ruff-specific (incl. dangling asyncio tasks)
  "PT",            # pytest style
]

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["S101"]  # assert is fine in tests
```

- On an existing project, add rule groups one at a time and fix or baseline them; do not mass-`noqa`.
- `ruff format` replaces Black; `ruff check --fix` replaces isort, pyupgrade, autoflake.

## 7. Type Checkers

| Tool | When |
|---|---|
| pyright | Default for new projects (`typeCheckingMode = "strict"` for new packages, `"standard"` when adopting gradually) |
| mypy | Keep when the project already uses it; `strict = true` on new modules, per-module overrides for legacy |
| ty (Astral) | Only if the project opts in; still pre-1.0 beta in late 2026 |

Gradual adoption: start with `standard` / non-strict, enable strict per package, never commit new `# type: ignore` without an error code and reason.

## 8. Other Useful Gates

| Tool | Purpose |
|---|---|
| `pre-commit` | Run Ruff and the type checker before commits (only if the project already uses it, or the user agrees) |
| `pip-audit` | Known-vulnerability check of dependencies |
| `vulture`, `pyscn` | Dead code, clones, complexity hot spots |
| `deptry` | Missing, unused or transitive-only dependencies |
| `sp-repo-review` | Checks `pyproject.toml` and repo setup against the Scientific Python guide |
