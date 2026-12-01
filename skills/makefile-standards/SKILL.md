---
name: makefile-standards
description: "Use when creating, editing, or reviewing a Makefile for any project, to apply a consistent, synced target convention (help, install, clean, lint, test, upgrade, verify, verify-fast, build, deploy, release) across all projects. Triggers on: makefile, make target, make mod, upgrade dependencies."
allowed-tools: Read, Write, Edit, Glob, Grep
---

# Makefile Standards

> One shared `Makefile` convention for every project (Node, Go, Python, frontend, backend...).
> Apply it when creating or editing any project's Makefile. It does not apply to the prompt-base
> framework's own tooling (see Exceptions).

## When to Use
- Creating a new Makefile for a project.
- Asked to "standardize" or "align" Makefiles across several projects.
- Reviewing an existing Makefile and finding targets that drift from the convention.

## Core Principles
1. **Fixed target names**: use exactly `help`, `install`, `clean`, `lint`, `test`, `upgrade`,
   `verify`, `verify-fast`, and when they apply `build`, `deploy`, `release`. No synonyms (`tests`, `setup`,
   `linting`, `update`).
2. **`upgrade` = move every dependency to its latest version** (like `go get -u ./... && go mod
   tidy` in Go), then **run `test` right after** to catch breaking changes. Different from `install`,
   which installs exactly what the lockfile pins and changes no versions.
3. **`help` is the default goal** (`.DEFAULT_GOAL := help`): `make` with no argument only prints the
   target list and has no other side effect.
4. **Every target has a `## <short description>` comment** on its line so `help` can parse it (see Reference).
5. **No empty or no-op targets** for things the project does not have: leave the target out.
6. **Logic longer than 1–2 commands goes into `scripts/<name>.sh`**; the Makefile only calls the script.
7. Every target is declared in `.PHONY`.
8. `deploy`/`release` never run automatically or without confirmation: follow the
   "ask before destructive or irreversible" rule (R4) and the 5-phase deployment process (`/deploy`).
9. **Two tiers, `verify-fast` and `verify`**: `verify-fast` is a very light gate (under 2–3 s, little RAM;
   fast lint and mechanical rule checks only) for the Stop hook (`verify_gate.py`), so several agent CLIs can
   run at once without stalling or running out of memory. `verify` is the full gate (whole test suite, e2e,
   integration), run before committing or finishing a task.

The full target table, the self-documenting `help` template and the checklist are in
`references/makefile-standards.md`.

## Anti-Patterns
- Renaming standard targets (`setup` for `install`, `tests` for `test`): breaks consistency
  across projects.
- Packing long multi-line `&&`/`;` logic straight into a target instead of moving it to `scripts/`.
- Adding `deploy`/`release` that run on their own in CI with no confirmation step.
- Copying the prompt-base framework's own targets (`registry`, `skill-check`, `memory-*`...) into
  application projects: that is framework tooling, not part of the shared convention.

## Exceptions
The `Makefile` at the root of the `prompt_base` repo does **not** follow this convention: it is tooling
specific to the framework (registry, skill-check, install-claude/install-gemini/install-codex, memory-*).
The convention applies only when creating or editing Makefiles for other application projects.
