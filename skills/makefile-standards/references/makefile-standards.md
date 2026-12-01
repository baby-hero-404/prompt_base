# Makefile Standards

> One shared `Makefile` convention for every project (Node, Go, Python, frontend, backend...).
> This is a **convention document**, not a file to include. Each project writes its own `Makefile`
> following it and maps the targets below to the real tools of its stack.

---

## Principles

1. **Fixed target names**: use exactly the names in the table below; no synonyms (no `tests`, `linting`, `setup`...).
2. **`help` is the first target and the default** (`.DEFAULT_GOAL := help`): running `make` with no argument prints the target list and does nothing else.
3. **Every target has a comment on its line**, in the form `## <short description>`, so `help` can parse it (see the template below).
4. **A target the stack does not need is left out, not created as an empty no-op.** For example, a project with no build step (plain scripts) declares no `build:`.
5. **No long inline tool invocations**: if the logic is longer than 1–2 commands, move it to `scripts/<name>.sh` and call that from the Makefile.
6. **Declare `.PHONY`** for every target (no real file shares its name).

---

## Standard targets

| Target | Required | Meaning |
|---|---|---|
| `help` | Yes | Lists every target with its description. Default goal. |
| `install` | Yes | Installs dependencies / sets up the local environment (idempotent). |
| `clean` | Yes | Removes build artifacts, caches, generated venvs; never touches source or user data. |
| `lint` | Yes | Static checks (formatter + linter) in check-only mode; changes no files. |
| `test` | Yes | Runs the test suite (unit, plus integration if any); exits non-zero on failure. |
| `upgrade` | Yes | Moves every dependency to its latest version (like `go get -u ./... && go mod tidy`), then runs `test` to catch breaking changes immediately. |
| `verify-fast` | Recommended | Very fast check (under 2–3 s, little RAM) for the agent CLI Stop hook (`verify_gate.py`). Fast lint, syntax and basic rule checks only, so several agent CLIs running at once do not stall or run out of memory. |
| `verify` | Yes | Full check (lint + test + rule checks), for pre-commit/CI or when finishing a task. |
| `build` | If it applies | Compiles/bundles a deployable artifact. |
| `deploy` | If it applies | Follows the 5-phase deployment process (`/deploy`); never runs unattended without the user's confirmation. |
| `release` | If it applies | Tags a version and publishes the artifact/package. Kept separate from `deploy` (release = package, deploy = put it on an environment). |

### Common optional targets (not required; use these names when present)

- `fmt`: auto-format (unlike `lint`, which only checks).
- `dev`: run in local dev mode (hot reload/watch).
- `audit`: security/dependency audit.

---

## Self-documenting `help` template

```make
.DEFAULT_GOAL := help

.PHONY: help
help: ## Show the target list
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

.PHONY: install
install: ## Install dependencies, set up the local environment
	@echo "TODO: install steps"

.PHONY: clean
clean: ## Remove build artifacts and caches
	@echo "TODO: clean steps"

.PHONY: lint
lint: ## Run static checks without changing files
	@echo "TODO: lint steps"

.PHONY: test
test: ## Run the test suite
	@echo "TODO: test steps"

.PHONY: upgrade
upgrade: ## Upgrade dependencies to their latest versions, then run tests
	@echo "TODO: upgrade steps (for example: go get -u ./... && go mod tidy)"
	@$(MAKE) test

.PHONY: verify-fast
verify-fast: ## Fast check for the agent Stop hook (under 2-3 s, little RAM)
	@echo "TODO: fast lint + quick rule checks (for example: lint-staged or a syntax check)"

.PHONY: verify
verify: ## Full check before commit/push (lint, test, rule checks)
	@$(MAKE) lint
	@$(MAKE) test
```

### `upgrade` per stack (examples)

| Stack | Upgrade command |
|---|---|
| Go | `go get -u ./... && go mod tidy` |
| Node (npm) | `npm update && npm outdated` (or `npx npm-check-updates -u && npm install` to cross major versions) |
| Node (pnpm) | `pnpm update --latest` |
| Python (uv) | `uv lock --upgrade && uv sync` |
| Python (pip) | `pip install --upgrade -r requirements.txt` (or `pip-compile --upgrade` with pip-tools) |
| Python (poetry) | `poetry update` |

Every other target (`build`, `deploy`, `release`, `fmt`, `dev`, `audit`...) follows the same
`<name>: ## <description>` pattern so `help` picks it up.

---

## Checklist when creating or standardizing a project's Makefile

- [ ] `help` is the default goal; `make` with no argument prints the right list.
- [ ] All 5 required targets exist: `install`, `clean`, `lint`, `test`, `upgrade`.
- [ ] A `verify` target exists, and ideally `verify-fast`, so the agent Stop hook (`verify_gate.py`) gates safely without stalling or exhausting RAM when several CLIs run.
- [ ] `build`/`deploy`/`release` exist if the stack needs them, under exactly these names.
- [ ] Every target has a `## comment` and is in `.PHONY`.
- [ ] Long logic lives in `scripts/`; the Makefile only calls it.
- [ ] `deploy`/`release` never run automatically in CI without confirmation (the "ask before destructive or irreversible" rule, R4).

---

## Note on this repo (`prompt_base`)

The `Makefile` at the root of this repo does **not** follow the convention above: it is tooling specific to
the prompt-base framework (registry, skill-check, install-claude/install-gemini/install-codex, memory-*) and should
not be forced into the standard target set. Use this document as the standard for Makefiles of other
application projects.
