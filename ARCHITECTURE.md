# Prompt Base Architecture

## 📋 Overview

Prompt Base is a global framework of **rules** and **skills** for Claude Code, Antigravity and Codex CLI. Any individual installs it once with `make install`; nothing in the repo is personal. Project memory is not part of the framework: it lives in each project (`docs/ai/`, opt-in).

| Component | Count | Source | Purpose |
|-----------|-------|--------|---------|
| **Rules** | 1 file | `AGENTS.md` | Always-on behavior: request classification, safety, R1–R11 |
| **Skills** | 61 (46 core, 15 in 4 packs) | `skills/*/SKILL.md`, `packs/pack-*/skills/*/SKILL.md` | Knowledge and procedures; 16 core skills run only when called by name |
| **Agents** | 0 | `agents/*.md` | Optional Claude Code subagents (persona agents archived) |
| **Shared tools** | — | `tools/*.py` | Memory, trust list and verify gate, used by hooks and skills |

---

## 🏗️ Components

### 1. Rules (always active)

- **Source**: `AGENTS.md`, the single source. `CLAUDE.md` in the repo only contains `@AGENTS.md`.
- **Installed**: `scripts/render_rules.py` renders it per tool (title, that tool's Layout column, tool paths) into `~/.claude/CLAUDE.md`, `~/.gemini/GEMINI.md` and `~/.codex/AGENTS.md`, between `<!-- prompt-base:start -->` / `<!-- prompt-base:end -->` markers. Text outside the markers is the user's.
- **Personal layer**: optional `~/.agents/personal.md` (template `docs/personal-template.md`), appended to the block as "Personal preferences". Read, never written, never in the repo.

### 2. Skills

- **Format**: [Agent Skills](https://agentskills.io) `SKILL.md` with `name` + `description` frontmatter; references and scripts beside it.
- **Activation**: each tool keeps every skill's description in context and loads the body when the task matches (progressive disclosure). No registry lookup at run time.
- **Run by name only** (`disable-model-invocation: true`, `agents/openai.yaml` `allow_implicit_invocation: false`): `brainstorm`, `build-skill`, `cleanup`, `create`, `create-skill`, `debug`, `deploy`, `enhance`, `grill-me`, `grill-with-docs`, `handoff`, `init-context`, `init-memory`, `record-decision`, `retro`, `wait-what`. Non-Nesting Invariant (`skill_contract.py`): no skill may invoke or delegate to a `disable-model-invocation: true` skill.
- **Run**: `/<name>` in Claude Code and Antigravity, `$<name>` or `/skills` in Codex.

### 3. Agents (optional)

Claude Code subagents in `agents/*.md`, installed to `~/.claude/agents/`. The repo currently ships none: the four persona agents were replaced by skills plus the built-in Explore / Plan / general-purpose subagents (`skills/app-builder/build-pipeline.md`). Archived agents live in `archive/agents/` (`make agent-archive` / `make agent-restore`).

---

## 📁 Repository Structure

```
prompt_base/
├── AGENTS.md                 ← Rules, single source (rendered per tool on install)
├── CLAUDE.md                 ← "@AGENTS.md" so Claude Code loads the rules in this repo
├── skills/<name>/SKILL.md    ← Core skills (installed by default; /init-memory's docs/ai templates live in skills/init-memory/templates/)
├── packs/pack-<name>/        ← Optional domain packs (installed via PACKS=web,backend,mobile,specialty or PACKS=all)
├── agents/                   ← Optional Claude Code subagents (installed; empty now)
├── tools/                    ← Shared runtime → ~/.agents/tools/
├── settings.json             ← Claude Code hooks, merged into ~/.claude/settings.json
├── hooks.gemini.json         ← Antigravity hooks, merged into ~/.gemini/config/hooks.json
├── scripts/                  ← Install, render, quality gates, usage report (not installed)
├── tests/, tools/tests/      ← Unit tests (make test)
├── evals/                    ← Golden tasks, judge template, pricing (not installed)
├── archive/                  ← Archived skills, agents, workflows (never installed)
├── docs/                     ← Guides, OpenSpecs, discovery reports, this repo's own docs/ai memory
└── registry.min.json         ← Build artifact for lint, trigger test, contract and usage report (not installed)
```

---

## 📦 Install Model

`make install` installs the shared runtime and all skills for Antigravity, Claude Code, and Codex, then offers a developer tool checklist in a terminal. Pass `PACKS=web,backend` to choose packs, `PACKS=none` for core skills only, or `PACKS=` to reuse the saved selection. Individual assistant targets such as `make install-codex` reuse the saved selection when `PACKS` is omitted.

| | Claude Code | Antigravity | Codex CLI |
|---|---|---|---|
| Rules | `~/.claude/CLAUDE.md` | `~/.gemini/GEMINI.md` | `~/.codex/AGENTS.md` |
| Skills | `~/.claude/skills/` | `~/.gemini/config/skills/` | `~/.agents/skills/` |
| Agents | `~/.claude/agents/` | — | — |
| Hooks | `~/.claude/settings.json` (merged) | `~/.gemini/config/hooks.json` (merged) | — |

1. **`install-agents`** validates `PACKS` before running `scripts/install.py --runtime`, which copies `tools/*.py` to `~/.agents/tools/` and replaces only files it wrote (hash on record) or an earlier release of the same tool; any other same-named file is kept and reported, and so is every tool that imports a kept one. `make install` then runs the three tool installers in order so they can update the shared ownership record. The shared home also holds the memory index (`~/.agents/prompt_base_memory/`), trust list (`~/.agents/prompt_base_trusted.txt`) and optional venv (`~/.agents/venv/`).
2. **`scripts/install.py <tool> [--packs ...]`** (stdlib only):
   - Renders the rules block first; broken markers or a corrupt record stop the install with nothing written.
   - Removes the files recorded for that tool in `~/.agents/prompt_base/installed.json` that still match their recorded hash (edited or added files stay and the folder is merged), then stages each entry beside its destination and moves it into place, so a failed copy changes nothing installed and an interrupted run is recorded before each publish. Copies core `skills/` plus selected `packs/pack-*/skills/` (and `agents/` for Claude) and records what it wrote alongside `"packs"`. Recorded entries outside that tool's skill/agent folders are ignored.
   - A destination that exists but is not recorded is skipped, never overwritten.
   - `.md` files get repo paths rewritten to installed ones (`tools/` → `~/.agents/tools/`, `skills/` and `packs/pack-*/skills/` → that tool's skills folder).
   - **First run without a record** (upgrade from the old whole-folder installer): requires positive legacy Prompt Base evidence in the tool home and removes pre-existing skill directories only when their entire tree matches a known Prompt Base version. The installer reports preserved same-name legacy skills, including skills under symlinked directories or from unselected packs. It never removes `~/.claude/projects` (transcripts) or untracked files.
3. **`scripts/install_settings.py` / `install_gemini_hooks.py`** merge hook entries into the user's settings, keeping the user's own entries.
4. **`scripts/install_dev_tools.py`** runs after the core install. It presents an optional checklist, resolves existing commands, and installs missing tools from the pinned catalog. Launchers under `~/.agents/prompt_base/dev-tools/bin/` apply privacy settings. The integration script merges missing RTK and Headroom entries and makes the local checks discoverable. [Optional developer tools](docs/developer-tools.md)

---

## 🧠 Skills (46 Core + 15 in Domain Packs = 61 Total)

### Core (`skills/`, installed by default)

| Skill | Description |
|---|---|
| `architecture` | System design and Ousterhout deep modules |
| `coding-standards` | Coding standards |
| `domain-modeling` | Ubiquitous Language alignment (`docs/ai/GLOSSARY.md`) |
| `explore-codebase` | Learn from an unfamiliar codebase with primary-source citations |
| `grilling` | Socratic decision-tree alignment primitive |
| `plan-writing` | Task breakdown |
| `pr` | Pull request synthesis (evidence, blast radius, reversibility) |
| `project-memory` | Persistent project memory, `GLOSSARY.md`, and ADRs |
| `writing-for-agents` | Token-efficient authoring for rules and skills |

### Optional Domain Packs (`packs/pack-<name>/skills/`, installed via `PACKS=...`)

| Pack | Skills |
|---|---|
| `pack-web` (4) | `react-nextjs-best-practices`, `ux-ui-pro-max`, `webapp-testing`, `webapp-audit` |
| `pack-backend` (5) | `nodejs-best-practices`, `python-best-practices`, `golang-best-practices`, `api-patterns`, `database-design` |
| `pack-mobile` (3) | `mobile-design`, `flutter-best-practices`, `flutter-flame-games` |
| `pack-specialty` (3) | `game-development`, `jupyter-notebooks`, `pdf-report-writing` |

### Process & Orchestration (`skills/`, installed by default)

| Category | Skills |
|---|---|
| **Testing** | `testing-patterns`, `tdd-workflow`, `lint-and-validate`, `verification-before-completion`, `rule-enforcement` |
| **Security** | `vulnerability-scanner` |
| **Ops** | `deployment-procedures` |
| **Meta & Dev** | `app-builder`, `openspec-authoring`, `subagent-driven-development`, `receiving-code-review`, `code-graph-analysis`, `makefile-standards`, `antigravity-ops` |
| **Cleanup** | `codebase-cleanup` (repo-wide sweep), `code-cleanup`, `code-simplifier`, `dead-code-removal`, `code-review` (two-axis parallel diff review), `architecture-audit`, `test-hygiene` |

---

### Run by name (16)

| Command | Purpose |
|---|---|
| `/brainstorm` | Explore options before building |
| `/build-skill` | Research, discovery, then new or upgraded skill |
| `/cleanup` | Post-task cleanup or repository sweep |
| `/create` | New application via `app-builder` (core-only safe) |
| `/create-skill` | Scaffold a new skill |
| `/debug` | 6-stage gated root-cause investigation |
| `/deploy` | Production deployment with pre-flight checks |
| `/enhance` | Improve existing code with tracer-bullet increments |
| `/grill-me` | Decision-tree alignment interview before acting |
| `/grill-with-docs` | Engineering alignment updating `GLOSSARY.md`, `DOMAIN.md`, and ADRs |
| `/handoff` | Compact session resume packet |
| `/init-context` | Read-only project survey |
| `/init-memory` | Opt-in persistent project memory (`docs/ai/`, including `GLOSSARY.md`) |
| `/record-decision` | Record an ADR from any agent |
| `/retro` | Post-session operational audit ranked by severity |
| `/wait-what` | Plain-language context recovery grounded in `GLOSSARY.md` |

---

## 🛡️ Per-Project Rules & Enforcement

Project-specific rules live in the project repo (`AGENTS.md`, `CLAUDE.md`, `.claude/rules/*.md`), not in the framework. Prose rules are advisory, so enforcement is layered:

1. **Memory (opt-in):** `/init-memory` distils the project's rules into ID-tagged invariants in `docs/ai/DOMAIN.md`.
2. **Convention:** every rule has a stable ID and a tag `[hook] [lint] [test] [review]` (`skills/init-memory/templates/rules/README.md`).
3. **Checks:** the `rule-enforcement` skill generates mechanical checks and wires them into the project's `verify` target.
4. **Gate:** the `Stop` hook (`tools/verify_gate.py`, registered via `settings.json` and merged by `scripts/install_settings.py`) runs `make verify` and blocks completion on failure. It is a no-op without a `verify` target and for any project not trusted by the user (`python3 tools/pb_trust.py --add`, list kept outside the repo, so a cloned repo cannot trust itself); it has a loop guard (`stop_hook_active`) and a timeout (`PB_VERIFY_TIMEOUT`, default 300s). To keep it fast it prefers a `verify-fast` target when the project defines one (run the full `make verify` before committing), and after a passing run it skips re-running while the git work tree is unchanged (fingerprint cached in `~/.agents/verify_cache/`; `PB_VERIFY_FORCE=1` disables the skip). The hook installers (`scripts/install_settings.py`, `scripts/install_gemini_hooks.py`) also drop legacy `~/.claude/tools` / `~/.gemini/tools` entries when the `~/.agents` twin exists (those paths are symlinks to the same files, so the hook would otherwise run twice).

---

## 🧠 Project Memory (shared by all agents)

**Opt-in per project:** nothing is created and no memory hook acts until the user runs `/init-memory` in that project (creates `docs/ai/` and adds it to the user-local trust list). `/init-context` is read-only. Source of truth is agent-neutral markdown in the project repo: `docs/ai/{PROFILE.md, DOMAIN.md, GLOSSARY.md, manifest.json, adr/, archive/}`. Hooks and databases are per-agent accelerators, rebuildable from that markdown. Model and layer table: `skills/project-memory/SKILL.md`.

| Tool | Role |
|------|------|
| `tools/memory_invariants.py` | Prints `DOMAIN.md` invariants; Claude hook re-injects them on the 1st and every 10th prompt (`PB_INVARIANT_EVERY`) |
| `tools/pb_trust.py` | User-local trust list (`--add`, `--remove`, `--list`); Stop gate and invariant hook need a trusted project, capture and recall also need `docs/ai/` (`PB_TRUST_ALL=1` bypasses) |
| `tools/memory_stale.py` | Compares `manifest.json` checksums with `autoRefreshTriggers`; `make memory-stale` |
| `tools/memory_status.py` | Read-only report; `make memory-status` |
| `tools/memory_compact.py` / `memory_recall.py` | Claude-only ADR capture and recall into the derived index |
| `tools/memory_adr.py` (`/record-decision`) | Hook-free ADR recording for agents without PreCompact (Gemini/Antigravity, Codex); reuses `memory_compact.py` helpers |

---

## 🚦 Recommended Flows

Skills in brackets load automatically when the task matches; `/name` skills are called by name.

### Quick Fix (Low Complexity)

```
Describe the fix → edit → run the project's tests
```

No plan or spec needed: confirm understanding, make a surgical edit, test.

### New Feature or Refactoring (Medium–High Complexity)

```
[openspec-authoring] → /enhance → [code-review]
```

1. `openspec-authoring` writes the plan of record in `docs/openspecs/<task>/`, sized to the task (`spec.md` for Small; `proposal.md`/`specs.md`/`tasks.md` for Medium; plus `design.md` for Large).
2. `/enhance` implements it, tracking progress in `tasks.md` checkboxes, and ends with `/cleanup`.
3. `code-review` checks the final diff before commit.

### New Application (High Complexity)

```
/brainstorm → [openspec-authoring] → [ux-ui-pro-max] → /create
```

1. `/brainstorm` explores approaches, stack options and trade-offs.
2. `openspec-authoring` writes the Large spec set.
3. `ux-ui-pro-max` produces the design system and UI foundation.
4. `/create` runs the `app-builder` pipeline (`skills/app-builder/build-pipeline.md`).

### Debugging (Variable Complexity)

```
/debug → reproducing test → fix → [code-review]
```

### Pre-Commit Quality Gate

```
[verification-before-completion] + [code-review]
```

Own-change leftovers go to `/cleanup`.

### Extending Prompt Base Itself

```
/create-skill (or make new-skill) → write SKILL.md → make skill-check → make registry → make verify → make install PACKS= DEV_TOOLS=no
```

See the [Skills Guide](docs/skills-guide.md).

---

## 🔗 Critical File Dependencies

| File | Depends On | Why? |
| ---- | ---------- | ---- |
| `AGENTS.md` | `scripts/render_rules.py`, `CLAUDE.md`, `tests/install/test_render_rules.py` | Single rules source; the Layout block keeps its markers and one column per tool. |
| `scripts/install.py` | `scripts/render_rules.py` (`SKILLS_DIRS`, `rewrite_paths`), `scripts/legacy_hooks.py`, `Makefile` (`PACKS` targets, `install-agents`), `README.md`, `tests/install/test_install.py`, `tests/install/test_install_safety.py` | Install paths, persistent `"packs"` selection, and complete-tree legacy ownership must stay in sync. |
| `scripts/install_dev_tools.py` | `Makefile`, `scripts/dev_tools.json`, `scripts/dev_tool_integrations.py`, `docs/developer-tools.md`, `tests/install/test_install_dev_tools.py` | Keep checklist choices, release checksums, launchers, and documented privacy settings in sync. |
| `registry.min.json` | `skills/*/SKILL.md` and `packs/pack-*/skills/*/SKILL.md` frontmatter (`make registry`) | Build artifact for lint, trigger test, contract, golden eval coverage, and usage report; not installed. |
| `scripts/skill_contract.py` | `AGENTS.md` (Non-Nesting Invariant), `packs/*/pack.json`, `tests/skills/test_skill_contract_non_nesting.py` | Enforces non-nesting (including inline-backticked commands) and pack install-scope boundaries. |
| `skills/init-memory/templates/GLOSSARY.md` | `skills/init-memory/SKILL.md`, `skills/project-memory/SKILL.md`, `skills/domain-modeling/SKILL.md`, `skills/grill-with-docs/SKILL.md`, `skills/wait-what/SKILL.md` | Shared Ubiquitous Language specification across memory and alignment skills. |
| `README.md` | `ARCHITECTURE.md` | General overview and setup. |
| `settings.json` (Stop hook) | `tools/verify_gate.py`, `tools/pb_trust.py`, `scripts/install_settings.py`, `scripts/install_gemini_hooks.py`, `scripts/legacy_hooks.py`, `tools/tests/test_verify_gate.py` | Hook command path and merge behavior must stay in sync. |
| `settings.json` (UserPromptSubmit) | `tools/memory_invariants.py`, `tools/memory_recall.py`, `tools/pb_trust.py` | Two hooks share the event; keep paths in sync. |
| `skills/rule-enforcement/` | `skills/init-memory/templates/rules/README.md`, `skills/init-memory/SKILL.md`, `AGENTS.md` | Share the rule ID + enforcement tag convention. |
| `docs/ai/manifest.json` | `tools/memory_stale.py`, `skills/init-memory/SKILL.md`, `skills/init-context/SKILL.md` | Staleness check reads/writes this file. |
| `skills/code-cleanup/`, `code-simplifier/`, `dead-code-removal/`, `code-review/`, `architecture-audit/`, `test-hygiene/`, `codebase-cleanup/` | `skills/cleanup/SKILL.md`, `skills/coding-standards/SKILL.md` | One owner per topic and the shared change-set definition; change them together. |
| Run-by-name skills (`disable-model-invocation: true`) | their `agents/openai.yaml` | Claude Code and Codex flags must agree. |
| `scripts/skill_usage.py` | `scripts/skill_lint.py`, `scripts/skill_archive.py`, `scripts/install.py` | Lint and archive reuse its review-date and dependency logic across core and pack skills. The installer excludes archived skills. |

---

## Skill Quality Gates

Prompt Base implements a 5-Tier Verification Pipeline for skills:
1. **Tier 1 (Linter)**: Syntax and metadata validation (`scripts/skill_lint.py`)
2. **Tier 2 (Trigger)**: Precision/Recall testing for keyword triggers (`scripts/trigger_test.py`)
3. **Tier 0 (Contract)**: Static analysis for path/tool/skill references (`scripts/skill_contract.py`)
4. **Tier 3 (Golden Eval)**: LLM-as-judge regression testing (`scripts/golden_eval.py`, offline tests in `scripts/test_golden_eval.py`)
5. **Tier 4 (Journal)**: Human-in-the-loop rollback tracking (`docs/reports/skill-feedback.md`)

Workflow: Edit -> `make skill-check` -> `make skill-eval` -> Merge -> Journal.

Archived skills (not installed, restorable): see `archive/skills/`.

Lifecycle: `make skill-usage` reports loads per agent, token cost, review age (`reviewed:` frontmatter, else last git change) and dependencies, and recommends KEEP / NEW / SLIM / REVIEW / UNUSED-DEPENDED / ARCHIVE. `make skill-archive SKILL=<name>` moves an unused skill (and its golden evals) to `archive/skills/` (not installed, not registered); `make skill-restore` brings it back for a `/build-skill` refresh. `skill_lint.py` warns when a skill has not been reviewed for 180 days.
