# Specification: python-best-practices

## 1. Deliverables
```
skills/python-best-practices/
├── SKILL.md                          # body <= 150 lines
├── references/
│   ├── style-and-structure.md        # PEP 8/20, naming, imports, layout, uv workflow
│   ├── typing-and-architecture.md    # modern typing, dataclass/Protocol, Pydantic at edges, DI, frameworks
│   ├── errors-logging-and-async.md   # exceptions, logging, asyncio, performance
│   ├── security-and-database.md      # secrets, sinks, passwords, SQLAlchemy 2.0, Alembic
│   ├── testing-and-tooling.md        # pytest, mocking, async tests, Ruff, type checkers
│   └── data-science.md               # NumPy/pandas/Polars: vectorization, copy semantics, dtypes, reproducibility
└── templates/pyproject.toml
agents/backend-specialist.md          # skill name + Python pre-flight
ARCHITECTURE.md, README.md            # skill name, workflow table and count
skills/app-builder/templates/python-fastapi/TEMPLATE.md
global_workflows/build-skill.md (new), global_workflows/create-skill.md (fix)
registry.min.json, tests/skills/trigger_cases.json
```

## 2. Requirements
| ID | Requirement |
|---|---|
| P1 | Step 0: read `requires-python`, lockfile, Ruff/type checker config, Makefile/CI commands; project config beats skill defaults; ask before adding a dependency |
| P2 | NEVER list = the 12 footguns in the discovery doc §5, each with its Ruff rule when one exists |
| P3 | Typing: `X \| None`, builtin generics, PEP 695, `Protocol`, `Self`, `override`; no `Any` in public APIs |
| P4 | Errors: specific exceptions, `raise ... from err`, handle once, log at the boundary |
| P5 | Async: `TaskGroup`, `asyncio.timeout`, bounded concurrency, `to_thread`, no blocking calls |
| P6 | Security/DB: Argon2id, `secrets`, dangerous sinks, bound params, SQLAlchemy 2.0 sessions, N+1 guard |
| P7 | New-project defaults: uv, `src/` for packages, Ruff, pyright, pytest, `requires-python >= 3.13` |
| P8 | Validation loop: `ruff format`, `ruff check`, type checker, `pytest` |
| P9 | Old topics stay reachable: framework decision tree, background tasks, async library map, layouts |
| P10 | `/build-skill` produces a discovery doc with verified sources before any skill file is written |

## 3. Acceptance
`make registry`, `make verify` pass; trigger precision/recall for the skill = 1.0; no remaining `python-patterns` reference outside history/discovery docs; `make install` done.
