# Proposal: Standardize the repo on Agent Skills

## Problem
The repo ships four kinds of artifact (rules, workflows, agents, skills) plus a discovery registry, a layout designed before the three supported tools converged on the Agent Skills standard (`SKILL.md`, published December 2025). Since then:

- **Workflows are a legacy format everywhere.** Claude Code merged custom commands into skills (`.claude/commands` still works, documented as the older format). Antigravity deprecated workflows ("keep working for now") and tells users to migrate them to skills. Codex never had them. Every skill can already be run as `/<name>`.
- **Codex reads user skills from `~/.agents/skills`.** `~/.codex/skills`, where `make install-codex` writes, is labeled deprecated in the Codex source and is no longer documented.
- **The 4 persona agents are unused.** The skill usage report (2026-12-01) shows 0 uses in 90 days; they cost ~300 description tokens per Claude session and are only named by `app-builder`, `/create` and `/orchestrate`.
- **Rules are copied by hand three times.** `CLAUDE.md`, `GEMINI.md` and `AGENTS.md` differ only in the title and the Layout table, and their symmetry is a `[review]`-only invariant.
- **The rules tell every agent to grep `registry.min.json`** before using a skill, which all three tools now do natively from skill descriptions.
- **The installer is unsafe on anyone else's machine.** The repo is a framework that individual users install as their own assistant, but `make install` runs `rm -rf` on the whole `~/.claude/skills`, `~/.claude/agents`, `~/.gemini/config/skills` and `~/.codex/skills`, and overwrites `~/.claude/CLAUDE.md`, `~/.gemini/GEMINI.md`, `~/.codex/AGENTS.md`. A user's own skills, agents and rules are destroyed.
- **Some shipped content is one person's convention:** `makefile-standards` is written in Vietnamese.
- **Leftover gaps found in the 2026-12-01 audit:** `make test` skips the 149 memory engine tests in `tools/tests/`; `skill_archive.py` leaves golden evals behind (`evals/golden/readme-generator/` belongs to an archived skill); `scripts/refactor_skills.py` is unreferenced.

## Goal
A framework any individual can install safely as their personal assistant: one artifact type for knowledge and procedures (skills), one rules source (`AGENTS.md`), install targets each tool documents today, an install that never touches what the user created, an optional personal layer that lives on the user's machine (never in the repo), and no leftovers from the old layout, without losing any slash command already in use.

## Success
- A fresh `make install` gives each tool the same rules and skill set from documented locations, and every kept slash command (`/brainstorm`, `/debug`, `/enhance`, `/init-context`, …) still runs as before.
- Changing a rule means editing one file.
- `make verify` runs every test in the repo and passes.
- Installing into a home directory that already has the user's own skills, agents and rules leaves all of them intact.
- The repo holds no data about any particular user.

## Assumptions
- Antigravity, Codex and Claude Code accept non-spec frontmatter keys in installed skills (evidence: `coding-standards` already ships `version` and `priority`, and Antigravity loaded it 0 errors over 90 days of logs).
- Claude Code does not read `~/.agents/skills`, so Claude keeps its own copy in `~/.claude/skills`.
- The user runs `make install` themselves after review (no install from the agent).

## Decisions (user, 2026-12-01)
| Topic | Decision | Why |
|---|---|---|
| Workflows | Convert the 11 with their own procedure to user-invoked skills; archive the 8 thin wrappers (`deep-solve`, `orchestrate`, `plan`, `restructure`, `review`, `status`, `test`, `ux-ui-pro`) | A wrapper that only says "activate skill X" is redundant once X is runnable as `/X`; fewer descriptions in every Antigravity session |
| Agents | Archive all 4 persona agents; keep an empty `agents/` for future task-shaped subagents | 0 uses; built-in Explore / Plan / general-purpose subagents cover delegation |
| Rules | `AGENTS.md` is the single source; installer renders `~/.claude/CLAUDE.md`, `~/.gemini/GEMINI.md`, `~/.codex/AGENTS.md`; repo `CLAUDE.md` becomes `@AGENTS.md`; repo `GEMINI.md` removed | AGENTS.md is the cross-tool standard and Antigravity reads it; removes a drift-prone copy step |
| Audience | A distributable framework for individual users, not one person's setup | User clarification, 2026-12-01 |
| Personal data | Never in the repo. Optional user-local `~/.agents/personal.md` (template in `docs/personal-template.md`) is inserted into the rendered rules at install when present | Each user personalizes without forking; Codex and Antigravity do not support `@import` |
| Project knowledge | Stays in each project (`docs/ai/`, project `AGENTS.md`, `.claude/rules/`) via `/init-memory` and `rule-enforcement`; no `knowledge/` folder here | Global repo = how the assistant works; project = what it knows about that project |
| Install ownership | Installer records what it wrote in `~/.agents/prompt_base/installed.json`, replaces only those paths, and writes rules into a marked block inside the user's existing rules file | Safe on machines with existing setups |
| Execution | Phase by phase, `make verify` after each phase, report before the next; no commit, no `make install` | User review between risky steps |

## Trade-offs
- **Gain:** one format, one rules file, documented paths, ~300 fewer agent-description tokens per Claude session, converted workflows cost 0 description tokens in Claude (`disable-model-invocation`).
- **Lose:** `/plan`, `/review`, `/test`, `/status`, `/ux-ui-pro`, `/orchestrate`, `/deep-solve`, `/restructure` disappear; replacements are `/openspec-authoring`, `/code-review`, `/testing-patterns`, `/ux-ui-pro-max`, `make registry`.
- **Risk:** Antigravity has no setting to stop a skill from auto-loading, so the 11 converted skills add their descriptions to every Antigravity session and could be picked without being asked; mitigated by descriptions that say "only when the user runs /<name>".

## Non-goals
- No new skill content beyond what the conversion needs (non-coding skills such as research, decision-making, writing are a later spec).
- No change to the memory engine, hooks or trust model.
- No packaging as a Claude Code plugin or marketplace.

## Out of Scope
- CI pipeline, ruff/pyright for the repo's Python, install version stamp (separate decisions; CI needs explicit approval).
- `Triggers on` for the 13 skills that lack it; golden evals for more skills.
- Re-researching skill content (`/build-skill`).

## Impact

### Components
Rules, workflows, agents, installer, skill tooling (`skill_usage`, `skill_archive`, `checklist`, `test_integration`, `generate_registry`), docs and project memory.

### Files
- **Create:** `docs/personal-template.md`, `skills/{brainstorm,build-skill,cleanup,create,create-skill,debug,deploy,enhance,init-context,init-memory,record-decision}/SKILL.md` (+ `agents/openai.yaml` each), `scripts/render_rules.py`, `tests/install/test_render_rules.py`, `agents/.gitkeep`
- **Move:** `global_workflows/*.md` → the skills above or `archive/workflows/`; `agents/*.md` → `archive/agents/`; `evals/golden/readme-generator/` → `archive/skills/readme-generator/evals/`
- **Modify:** `skills/makefile-standards/**` (English), `AGENTS.md`, `CLAUDE.md`, `Makefile`, `install.manifest.json`, `scripts/{install_manifest,skill_usage,skill_archive,checklist,test_integration,generate_registry,cleanup.sh}`, `tests/skills/test_skill_usage.py`, `skills/app-builder/**`, `skills/{plan-writing,rule-enforcement,python-best-practices,testing-patterns}` (slash references), `projects/_template/rules/README.md`, `README.md`, `ARCHITECTURE.md`, `docs/{components,skills-guide,quality-gates-summary}.md`, `docs/ai/{PROFILE,DOMAIN,manifest.json}`
- **Delete:** `GEMINI.md`, `scripts/refactor_skills.py`, `global_workflows/`

### Public API
User-facing slash commands: 11 kept with the same names, 8 removed (replacements above). `make` targets unchanged.

### Migration
`make install` once. The first run has no ownership record, so it treats as owned exactly the names this repo ships or archived (skills, agents, workflows) and the whole files it wrote before (rules files without a marked block are backed up to `<file>.pb-backup` before the block is written). It removes the old `~/.claude/global_workflows`, dangling `~/.claude/commands` links, `~/.gemini/config/global_workflows` and `~/.codex/skills` (all written by earlier installs) and writes skills to `~/.agents/skills` for Codex.

### Backward Compatibility
Installed copies keep working until `make install` runs. Archived workflows and agents can be restored (`make agent-restore`, `git mv` for workflows). Projects that relied on `~/.codex/skills` keep working (Codex still reads it) until the next install removes it.
