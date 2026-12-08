# Project Profile

## Identity
- **Project Name:** Prompt Base (`my_projects-prompt_base`)
- **Type:** Distributable framework of global rules and skills for Claude Code, Antigravity and Codex CLI. Any individual installs it with `make install`; nothing in the repo is personal. Project memory is per project (`docs/ai/`, opt-in), not part of the global install.
- **Primary Languages:** Python 3 (stdlib for installers and gates), Markdown, GNU Makefile.

## Architecture
**Key Components:**
- **Rules (`AGENTS.md`):** Single source, rendered per tool by `scripts/render_rules.py` into a marked block in `~/.claude/CLAUDE.md`, `~/.gemini/GEMINI.md`, `~/.codex/AGENTS.md`; optional user-local `~/.agents/personal.md` appended. Repo `CLAUDE.md` is only `@AGENTS.md`.
- **Skills (`skills/` + `packs/`):** 61 skills total (46 core skills under `skills/<name>/SKILL.md`, 15 optional domain skills across `packs/pack-{web,backend,mobile,specialty}/skills/`). 16 core skills run by name only (`brainstorm`, `build-skill`, `cleanup`, `create`, `create-skill`, `debug`, `deploy`, `enhance`, `grill-me`, `grill-with-docs`, `handoff`, `init-context`, `init-memory`, `record-decision`, `retro`, `wait-what`) via `disable-model-invocation: true` + `agents/openai.yaml`.
- **Agents (`agents/`):** Optional Claude Code subagents; none shipped (persona agents archived in `archive/agents/`).
- **Installer (`scripts/install.py`):** Shares the ownership record `~/.agents/prompt_base/installed.json`, including the persistent `"packs"` selection, across three tool installers that Make runs in order. Reinstalls replace recorded paths. First-run migration reports preserved same-name legacy skills and requires a legacy footprint plus a complete-tree match before removing a legacy skill directory. Hooks are merged by `scripts/install_settings.py` / `install_gemini_hooks.py`.
- **Registry (`registry.min.json`):** Build artifact for lint, trigger test, contract and usage report; not installed.
- **Quality gates:** Tier 1 Lint (`skill_lint.py`), Tier 2 Trigger test (`trigger_test.py`), Tier 0 Contract (`skill_contract.py`), Tier 3 Golden Eval (`golden_eval.py`), Tier 4 Journal (`skill-feedback.md`); unit tests in `tests/`, `tools/tests/`.
- **Context Memory Engine:** Opt-in per project: ADR capture (`PreCompact`) and recall (`UserPromptSubmit`) hooks, tools in `tools/` installed to `~/.agents/tools/`.

## Tech Stack
- Content: Markdown, YAML frontmatter, JSON
- Tooling: Python 3.9+ (stdlib preferred; PyYAML for registry/gates), GNU Make
- Quality & Testing: Python `unittest`, lint/trigger/contract scripts, golden eval (Gemini API), fastembed / sqlite-vec (optional memory engine venv)
- Distribution: `git clone` + `make install` into `~/.claude`, `~/.gemini`, `~/.codex`, `~/.agents`

## Repository Map
- `AGENTS.md`: Global rules (single source); `CLAUDE.md`: `@AGENTS.md`
- `ARCHITECTURE.md`: Architecture, install model, file dependency matrix
- `skills/`: Core skills (installed by default); `packs/`: optional domain packs (`make install` installs all; narrow with `PACKS=...`); `agents/`: optional subagents (installed)
- `tools/`: Shared runtime (memory, trust, verify gate) → `~/.agents/tools/`
- `scripts/`: Installer, rules renderer, gates, registry generator, usage report, archive (not installed)
- `tests/`, `tools/tests/`: Unit tests (`make test`)
- `evals/`: Golden tasks, judge template, pricing
- `archive/`: Archived skills, agents, workflows (never installed)
- `docs/`: Guides, OpenSpecs, discovery reports, `personal-template.md`, this repo's `docs/ai` memory
- `Makefile`: `install[-agents|-claude|-gemini|-codex]`, `audit`, `test`, `verify`, `registry`, `new-skill`, `skill-check`, `skill-eval`, `skill-usage`, `skill-archive`/`restore`, `agent-archive`/`restore`, `memory-*`, `trust`
