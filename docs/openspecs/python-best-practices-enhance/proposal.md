# Proposal: python-patterns → python-best-practices

## Why
`python-patterns` (61-line SKILL.md, 3 short references) is mostly a framework picker. It has no Step 0, no footgun list, outdated typing (`Optional[T]`), almost nothing on errors, logging, security, databases or testing, and no `Triggers on` (so no trigger tests). Research: [DISCOVERY-python-skills.md](../../discovery/DISCOVERY-python-skills.md).

## What changes
- Rename the skill to `python-best-practices` (matches `golang-`, `nodejs-`, `flutter-best-practices`) and update every reference.
- Rewrite SKILL.md on the golang template: Step 0, NEVER list, errors, selective loading, defaults for new projects, validation loop.
- Replace the 3 old references with 6 topic references (including data science) and add `templates/pyproject.toml`.
- Add a Python pre-flight checklist to `backend-specialist`; add trigger cases.
- Bring the `app-builder` FastAPI template in line (Python 3.13+, uv).
- Add a `/build-skill` workflow (research → discovery → decisions → OpenSpec → scaffold → write → gates) and fix `/create-skill`, which documents a `--category` flag the scaffolder does not accept.

## Decisions (user, 2026-12-01)
| Topic | Decision |
|---|---|
| Name | Rename to `python-best-practices` |
| Type checker for new projects | pyright; keep the project's mypy/ty when configured |
| Scope | + security/DB, logging, data science, `pyproject.toml` template |
| Extras | Also fix the FastAPI template; leave the empty `skills/tech/` folders |

## Out of scope
Deleting the 15 empty untracked folders under `skills/tech/`; golden eval tasks.
