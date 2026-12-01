# Design: Standardize the repo on Agent Skills

## Key Decisions
- **Decision:** Workflows become skills with the same name and user-only invocation.
- **Reason:** Every supported tool runs a skill as `/<name>`; keeping names preserves habits and usage history; user-only invocation preserves the old workflow semantics (never auto-run).

- **Decision:** `AGENTS.md` with a marked Layout block, rendered per tool by `scripts/render_rules.py` during install.
- **Reason:** The three copies differ only in title and Layout rows; rendering removes manual sync while each installed file still shows the right paths.

- **Decision:** Codex skills go to `~/.agents/skills`; Claude keeps `~/.claude/skills`; Antigravity keeps `~/.gemini/config/skills`.
- **Reason:** Each is the documented user-scope path for that tool today. `~/.agents` already holds the shared runtime.

- **Decision:** `registry.min.json` stays as a build artifact for lint, trigger tests and the usage report, but is no longer installed or mentioned in rules.
- **Reason:** No installed tool reads it (checked: only `scripts/` and workflows do); native discovery replaced the "grep the registry" step.

- **Decision:** Ownership record plus marked rules block instead of wiping directories and overwriting rules files.
- **Reason:** The repo is installed by many individuals; their own skills, agents and rules must survive install and reinstall.

- **Decision:** Personal layer is a user-local file rendered into the rules block, not a repo folder.
- **Reason:** Keeps personal data out of git and works in tools without `@import`; long personal context can later become a user-local skill.

## Approach
Prerequisite tooling first (tests and scripts that assume `global_workflows/` or agents), then content moves, then the installer, then docs. Each phase leaves `make verify` green so a stop between phases leaves a working repo.

## Alternatives Considered
- **Keep workflows, add skills on top:** rejected; two formats for the same thing, and Antigravity is retiring workflows.
- **Ship as a Claude Code plugin:** rejected for now; covers one of three tools and changes how the user installs.
- **Keep three rules files plus a symmetry check:** rejected by the user in favor of a single source.
- **Install one shared `~/.agents/skills` for every tool:** rejected; Claude Code and Antigravity do not read it.

## Architecture
```mermaid
flowchart LR
    A["AGENTS.md (source)"] -->|render_rules.py claude| B["~/.claude/CLAUDE.md"]
    A -->|render_rules.py gemini| C["~/.gemini/GEMINI.md"]
    A -->|render_rules.py codex| D["~/.codex/AGENTS.md"]
    S["skills/ (incl. 11 converted workflows)"] --> E["~/.claude/skills"]
    S --> F["~/.gemini/config/skills"]
    S --> G["~/.agents/skills (Codex)"]
```

## Interfaces & Contracts
- **Converted skill frontmatter:**
  ```yaml
  ---
  name: brainstorm
  description: "Use when the user runs /brainstorm to explore several options before building. Only on explicit request."
  disable-model-invocation: true
  ---
  ```
  plus `agents/openai.yaml`:
  ```yaml
  policy:
    allow_implicit_invocation: false
  ```
  The `$ARGUMENTS` placeholder stays in the body (supported by Claude Code; harmless elsewhere).
- **Layout block in `AGENTS.md`:** between `<!-- layout:start -->` and `<!-- layout:end -->`, a table with columns `What | Claude Code | Antigravity | Codex`. `render_rules.py <target> <out>` replaces the title line, the "Installed globally at" line, and the table with a two-column table for that target.
- **`skill_usage.py`:** a `command` event whose name is a skill counts as a use (agent `claude`); the workflow inventory is removed.
- **`skill_archive.py`:** `RULE_FILES = ("AGENTS.md",)`; moves `evals/golden/<name>/` alongside the skill; tolerates a missing Agents section.

## Security Boundaries
- `~/.agents/prompt_base/installed.json` lists every path the installer wrote, per tool. Reinstall removes listed paths that are no longer shipped, then writes and records the new set.
- First run (no record): owned = names under `skills/`, `archive/skills/`, `archive/agents/`, `archive/workflows/`, the 4 persona agents, `global_workflows/` copies and dangling `~/.claude/commands` links pointing into `~/.claude/global_workflows`. Anything else is left alone.
- Rules: render into the marked block; if the file exists without a block, copy it to `<file>.pb-backup` once, then append the block. A previous whole-file install is recognized by its title line (`# CLAUDE.md - Prompt Base`, …) and replaced by the block after the backup.
- `~/.agents/personal.md` is read, never written.
- No new network access, dependencies or hooks.

## Performance Considerations
N/A at runtime. Token effect per session: Claude −~300 (agents) and 0 for converted skills; Antigravity +~11 short descriptions, −registry grep step.

## Observability
### Metrics
- Next `make skill-usage`: converted skills appear in the skills table with their slash-run counts; no Workflows section.
### Logging
N/A.
### Tracing
N/A.

## Risks
- **Antigravity auto-picks a side-effect skill (`/deploy`, `/create`).** Mitigation: explicit "only on explicit request" in the description; `deploy` body starts with a confirmation step.
- **`~/.agents/skills` collides with skills the user installed there by hand.** Mitigation: installer only replaces names it owns.
- **Gemini CLI also reads `~/.agents/skills`** and may list skills twice if the user uses it alongside Antigravity paths. Accepted; noted in README.
- **A missed reference to a removed slash command.** Mitigation: Phase 6 grep gate for the 8 names and for `global_workflows` / `registry.min.json` in installable files.
