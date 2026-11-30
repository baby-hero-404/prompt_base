# Prompt Base Architecture

## 📋 Overview

Prompt Base is a **global-only** modular framework installed in `~/.gemini`, `~/.claude`, and `~/.codex`. It consists of **3 component types** and supporting infrastructure:

| Component | Count | Purpose |
|-----------|-------|---------|
| **Rules** | 1 file | Persistent behavior (`GEMINI.md`, `CLAUDE.md`, or `AGENTS.md`) |
| **Workflows** | 19 | On-demand slash command procedures |
| **Skills** | 64 | Auto-triggered knowledge modules |
| **Agents** | 14 | Specialist AI personas |

---

## 🏗️ 3 Component Types

### 1. Rules (Always Active)

- **File**: `~/.gemini/GEMINI.md`, `~/.claude/CLAUDE.md`, or `~/.codex/AGENTS.md`
- **Purpose**: Define how the agent always behaves — coding style, safety constraints, architecture patterns.
- **Scope**: Applied to ALL projects automatically.

### 2. Workflows (On-Demand Modes)

- **Path**: `~/.gemini/config/global_workflows/*.md`
- **Purpose**: Define how the agent behaves temporarily, triggered via slash commands.
- **Activation**: `/plan`, `/review`, `/create`, `/debug`, etc.
- **Scope**: Global — available in all workspaces.

### 3. Skills (Auto-Triggered)

- **Path**: `~/.gemini/config/skills/*/SKILL.md`
- **Purpose**: Specialized knowledge modules automatically invoked when relevant.
- **Activation**: Keyword matching via `registry.min.json`.
- **Scope**: Global — available in all workspaces.

---

## 📁 Directory Structure

All documentation uses `{FRAMEWORK_ROOT}` as a placeholder that resolves to `~/.gemini`, `~/.claude`, or `~/.codex`.

```
{FRAMEWORK_ROOT}/                          (~/.gemini, ~/.claude, or ~/.codex)
├── GEMINI.md / CLAUDE.md / AGENTS.md      ← Rules (always active, all projects — persona, classifier, memory rules folded in)
├── ARCHITECTURE.md                        ← This file
├── registry.min.json                      ← Unified metadata index
│
├── agents/                                ← 14 Specialist Agent definitions
│   ├── orchestrator.md
│   ├── frontend-specialist.md
│   ├── backend-specialist.md
│   └── ...
│
├── global_workflows/                              ← Workflows (slash commands)
│   ├── brainstorm.md
│   ├── plan.md
│   ├── create.md
│   ├── debug.md
│   ├── deploy.md
│   ├── enhance.md
│   ├── init-context.md
│   ├── init-memory.md
│   ├── orchestrate.md
│   ├── record-decision.md
│   ├── restructure.md
│   ├── review.md
│   ├── status.md
│   ├── test.md
│   ├── deep-solve.md
│   └── ux-ui-pro.md
│
├── skills/                                ← Skills (auto-trigger)
│   ├── core/                              ← Core skills (9)
│   ├── tech/                              ← Technology skills (16)
│   ├── process/                           ← Process skills (24+)
│   └── custom/                            ← Custom/user skills
│
├── evals/                                 ← Evaluation suites & pricing
│   ├── golden/                            ← Golden tasks and judge template
│   └── pricing.json                       ← Model pricing configuration (user-maintained)
│
└── projects/                               ← Project templates
```

---

## 📦 Installation & Distribution (Manifest Flow)

Prompt Base is installed globally to `~/.gemini`, `~/.claude`, and `~/.codex` using a strict, manifest-driven flow, with shared runtime centralized in `~/.agents/`:

1. **`~/.agents/`**: Canonical shared home for tools (`~/.agents/tools/`), global memory (`~/.agents/prompt_base_memory/`), trust list (`~/.agents/prompt_base_trusted.txt`), and heavy virtualenv (`~/.agents/venv/`).
2. **`install.manifest.json`**: Defines the targets, inclusion globs (`*`), and strict exclusions (`docs/`, `scripts/`, `.git*`, `Makefile`, etc.).
3. **`scripts/install_manifest.py`**: A zero-dependency Python script that reads the manifest and performs a filtered file copy. It safely overwrites read-only destinations and prunes excluded files during traversal.
4. **`make install`**: Sets up `~/.agents/` first, installs manifest files to all targets, symlinks `tools/` to `~/.agents/tools/`, and runs post-install assertions to guarantee `registry.min.json` and core directories were copied successfully.

---

## 📚 The "Librarian" Pattern

Prompt Base uses **Progressive Disclosure** to manage complexity. Skills remain dormant until activated.

1. **Discovery**: Orchestrator consults `registry.min.json`.
2. **Activation**: The system loads the specific `SKILL.md` required for the task.
3. **Execution**: The specialized agent performs the task.
4. **Pruning**: Knowledge is cleared after task completion to maintain context window efficiency.

---

## 🤖 Agents (14)

| Category            | Agents                                                                                             |
| ------------------- | -------------------------------------------------------------------------------------------------- |
| **Core**            | `orchestrator`, `project-planner`, `explorer-agent`                                                |
| **Dev**             | `frontend-specialist`, `backend-specialist`, `mobile-developer`                                    |
| **Quality**         | `test-engineer`, `debugger`, `performance-optimizer`, `documentation-writer`                       |
| **Infra/Sec**       | `devops-engineer`, `security-auditor`, `database-architect`                                        |
| **Growth & Search** | `seo-specialist`                                                                                   |

---

## 🧠 Skills (64)

### Core

| Skill                | Description               |
| -------------------- | ------------------------- |
| `coding-standards`         | Coding standards          |
| `brainstorming`      | Socratic discovery        |
| `plan-writing`       | Task breakdown            |
| `architecture`       | System design             |
| `behavioral-modes`   | Operational personas      |
| `parallel-agents`    | Multi-perspective analysis|
| `explore-codebase`   | Learn from an unfamiliar codebase |
| `project-memory`     | Persistent project memory and ADRs |

### Technology

| Category    | Skills                                                                              |
| ----------- | ----------------------------------------------------------------------------------- |
| **Web**     | `react-patterns`, `nextjs-best-practices`, `tailwind-patterns`, `typescript-expert` |
| **Backend** | `nodejs-best-practices`, `python-best-practices`, `prisma-expert`, `nestjs-expert`, `golang-best-practices`, `api-patterns` |
| **Mobile**  | `mobile-design`, `flutter-best-practices`, `flutter-flame-games`                    |
| **Other**   | `database-design`, `docker-expert`, `game-development`, `ux-ui-pro-max`, `mcp-builder`, `jupyter-notebooks`, `app-builder`, `stitch-prompt-gen`, `pdf-report-writing` |

### Process

| Category    | Skills                                                                              |
| ----------- | ----------------------------------------------------------------------------------- |
| **Testing** | `testing-patterns`, `tdd-workflow`, `webapp-testing`, `lint-and-validate`, `verification-before-completion`, `rule-enforcement` |
| **Security**| `vulnerability-scanner`, `red-team-operations`                           |
| **Growth**  | `seo-fundamentals`, `geo-fundamentals`                                              |
| **Ops**     | `deployment-procedures`, `server-management`, `bash-linux`, `powershell-windows`    |
| **Meta & Dev**| `documentation-templates`, `i18n-localization`, `openspec-authoring`, `subagent-driven-development`, `receiving-code-review`, `readme-generator`, `code-graph-analysis`, `performance-profiling`, `systematic-debugging`, `makefile-standards`, `rtk-token-killer`, `tech-research-framework`, `antigravity-ops` |
| **Cleanup**   | `codebase-cleanup` (repo-wide sweep), `code-cleanup`, `code-simplifier`, `dead-code-removal`, `code-review` (final diff), `architecture-audit`, `test-hygiene` |

---

## 🔄 Workflows (19)

| Command         | Description                   |
| --------------- | ----------------------------- |
| `/brainstorm`   | Socratic discovery            |
| `/create`       | Create new features           |
| `/debug`        | Debug issues                  |
| `/deploy`       | Deploy application            |
| `/enhance`      | Improve existing code         |
| `/orchestrate`  | Multi-agent coordination      |
| `/plan`         | Task breakdown                |
| `/status`       | Check project status          |
| `/test`         | Run tests                     |
| `/init-context` | Initialize MVC (read-only)    |
| `/init-memory`  | Opt-in persistent memory      |
| `/record-decision` | Record an ADR from any agent |
| `/deep-solve`   | JIT Knowledge workflow        |
| `/restructure`  | Maintenance & registry update |
| `/review`       | Pre-commit audit              |
| `/cleanup`      | Post-task cleanup or repo sweep |
| `/create-skill` | Scaffold a new skill          |
| `/build-skill`  | Research → discovery → new or upgraded skill |
| `/ux-ui-pro`    | Design intelligence           |

---

## 🛡️ Per-Project Rules & Enforcement

Project-specific rules live in the project repo (`AGENTS.md`, `CLAUDE.md`, `.claude/rules/*.md`), not in the framework. Prose rules are advisory, so enforcement is layered:

1. **Memory (opt-in):** `/init-memory` distils the project's rules into ID-tagged invariants in `docs/ai/DOMAIN.md`.
2. **Convention:** every rule has a stable ID and a tag `[hook] [lint] [test] [review]` (`projects/_template/rules/README.md`).
3. **Checks:** the `rule-enforcement` skill generates mechanical checks and wires them into the project's `verify` target.
4. **Gate:** the `Stop` hook (`tools/verify_gate.py`, registered via `settings.json` and merged by `scripts/install_settings.py`) runs `make verify` and blocks completion on failure. It is a no-op without a `verify` target and for any project not trusted by the user (`python3 tools/pb_trust.py --add`, list kept outside the repo, so a cloned repo cannot trust itself); it has a loop guard (`stop_hook_active`) and a timeout (`PB_VERIFY_TIMEOUT`, default 300s). To keep it fast it prefers a `verify-fast` target when the project defines one (run the full `make verify` before committing), and after a passing run it skips re-running while the git work tree is unchanged (fingerprint cached in `~/.agents/verify_cache/`; `PB_VERIFY_FORCE=1` disables the skip). The hook installers (`scripts/install_settings.py`, `scripts/install_gemini_hooks.py`) also drop legacy `~/.claude/tools` / `~/.gemini/tools` entries when the `~/.agents` twin exists (those paths are symlinks to the same files, so the hook would otherwise run twice).

---

## 🧠 Project Memory (shared by all agents)

**Opt-in per project:** nothing is created and no memory hook acts until the user runs `/init-memory` in that project (creates `docs/ai/` and adds it to the user-local trust list). `/init-context` is read-only. Source of truth is agent-neutral markdown in the project repo: `docs/ai/{PROFILE.md, DOMAIN.md, manifest.json, adr/, archive/}`. Hooks and databases are per-agent accelerators, rebuildable from that markdown. Model and layer table: `skills/project-memory/SKILL.md`.

| Tool | Role |
|------|------|
| `tools/memory_invariants.py` | Prints `DOMAIN.md` invariants; Claude hook re-injects them on the 1st and every 10th prompt (`PB_INVARIANT_EVERY`) |
| `tools/pb_trust.py` | User-local trust list (`--add`, `--remove`, `--list`); Stop gate and invariant hook need a trusted project, capture and recall also need `docs/ai/` (`PB_TRUST_ALL=1` bypasses) |
| `tools/memory_stale.py` | Compares `manifest.json` checksums with `autoRefreshTriggers`; `make memory-stale` |
| `tools/memory_status.py` | Read-only report; `make memory-status` |
| `tools/memory_compact.py` / `memory_recall.py` | Claude-only ADR capture and recall into the derived index |
| `tools/memory_adr.py` (`/record-decision`) | Hook-free ADR recording for agents without PreCompact (Gemini/Antigravity, Codex); reuses `memory_compact.py` helpers |

---

## 🚦 Recommended Flows by Use Case

Choose the right command pipeline based on what you need to accomplish. Each flow is designed to keep context lean and results precise.

### Quick Fix (Low Complexity)

> **Use when:** Fixing a known bug, typo, or making a small isolated change.

```
Describe the fix → Edit directly → /test
```

No plan or spec needed. The agent applies the Socratic Gate lightly (confirms understanding), makes surgical edits, and runs tests.

### New Feature or Refactoring (Medium–High Complexity)

> **Use when:** Adding a new module, refactoring existing architecture, or implementing a multi-file change.

```
/plan → [openspec-authoring] → /create or /enhance → /review
```

1. `/plan` runs Socratic discovery and drafts the high-level roadmap (phases, agent assignments).
2. The `openspec-authoring` skill decomposes the approved roadmap into a spec set sized to task complexity (`docs/openspecs/{task}/`: `spec.md` alone for Small, `proposal.md`/`specs.md`/`tasks.md` for Medium, plus `design.md` for Large). The roadmap content lands in `proposal.md`/`tasks.md` (the OpenSpec set IS the plan of record; no legacy `docs/plans/` is used).
3. `/create` or `/enhance` implements the tasks defined in the spec set, tracking state via `tasks.md` checkboxes.
4. `/review` performs a pre-commit quality check before merging.

### New Application (High Complexity)

> **Use when:** Building a project from scratch (e.g., SaaS dashboard, e-commerce app).

```
/brainstorm → /plan → /ux-ui-pro → [openspec-authoring] → /create
```

1. `/brainstorm` explores approaches, tech stack options, and trade-offs.
2. `/plan` maps out the architecture and milestones.
3. `/ux-ui-pro` generates a professional design system and UI foundation.
4. `openspec-authoring` writes the execution contract (Large-task spec set: proposal, design, specs, tasks).
5. `/create` scaffolds and implements the full application with multi-agent coordination.

### Debugging & Troubleshooting (Variable Complexity)

> **Use when:** Investigating errors, crashes, or unexpected behavior.

```
/debug → /test → Fix → /review
```

1. `/debug` activates systematic investigation: gathers error context, forms hypotheses, tests each one.
2. `/test` creates a reproducing test case to confirm root cause.
3. The agent applies a surgical fix and explains the root cause.
4. `/review` validates the fix before commit.

### Pre-Commit Quality Gate

> **Use when:** About to commit or push changes. Works at any complexity level.

```
/review
```

Runs `verification-before-completion` and the `code-review` skill to audit changes against coding standards, test coverage, and security checklist. Own-change leftovers go to `/cleanup`.

### Extending Prompt Base Itself

> **Use when:** Adding new skills, agents, or workflows to this framework.

```
Create SKILL.md → Register in registry.min.json → make audit
```

1. Create the skill directory and `SKILL.md` following the [Skills Guide](docs/skills-guide.md).
2. Add the entry to `registry.min.json`.
3. Run `make audit` to validate structural consistency across the framework.

---

## 📊 Statistics

| Metric              | Value |
| ------------------- | ----- |
| **Total Agents**    | 14    |
| **Total Skills**    | 64    |
| **Total Workflows** | 19    |

---

## 🔗 Critical File Dependencies

| File | Depends On | Why? |
| ---- | ---------- | ---- |
| `{FRAMEWORK_ROOT}/registry.min.json` | All `.md` files in `{FRAMEWORK_ROOT}/agents/` and `{FRAMEWORK_ROOT}/skills/` | Source of truth for paths and descriptions. |
| `{FRAMEWORK_ROOT}/GEMINI.md` / `CLAUDE.md` | Self-contained | Governance and rule enforcement. |
| `ARCHITECTURE.md` | `{FRAMEWORK_ROOT}/registry.min.json` | Statistics and module overview. |
| `README.md` | `ARCHITECTURE.md` | General project overview and setup. |
| `settings.json` (Stop hook) | `tools/verify_gate.py`, `tools/pb_trust.py`, `scripts/install_settings.py`, `scripts/install_gemini_hooks.py`, `scripts/legacy_hooks.py`, `tools/tests/test_verify_gate.py` | Hook command path and merge behavior must stay in sync. |
| `skills/rule-enforcement/` | `projects/_template/rules/README.md`, `global_workflows/init-memory.md`, `CLAUDE.md` / `GEMINI.md` | Share the rule ID + enforcement tag convention. |
| `CLAUDE.md` | `GEMINI.md` | Same rules; only install paths differ. Edit both together. |
| `docs/ai/manifest.json` | `tools/memory_stale.py`, `global_workflows/init-memory.md`, `global_workflows/init-context.md`, `global_workflows/status.md` | Staleness check reads/writes this file. |
| `skills/code-cleanup/`, `code-simplifier/`, `dead-code-removal/`, `code-review/`, `architecture-audit/`, `test-hygiene/`, `codebase-cleanup/` | `global_workflows/cleanup.md`, `skills/coding-standards/SKILL.md` | One owner per topic and the shared change-set definition; change them together. |
| `settings.json` (UserPromptSubmit) | `tools/memory_invariants.py`, `tools/memory_recall.py`, `tools/pb_trust.py` | Two hooks share the event; keep paths in sync. |

---

## 🔗 Quick Reference

| Need        | Agent                 | Category       |
| ----------- | --------------------- | -------------- |
| Web App     | `frontend-specialist` | UI/UX & Growth |
| API         | `backend-specialist`  | API & Logic    |
| Discovery   | `orchestrator`        | Orchestration  |
| Efficiency  | `orchestrator`        | Orchestration  |
| Quality     | `test-engineer`       | Quality        |

## Skill Quality Gates

Prompt Base implements a 5-Tier Verification Pipeline for skills:
1. **Tier 1 (Linter)**: Syntax and metadata validation (`scripts/skill_lint.py`)
2. **Tier 2 (Trigger)**: Precision/Recall testing for keyword triggers (`scripts/trigger_test.py`)
3. **Tier 0 (Contract)**: Static analysis for path/tool/skill references (`scripts/skill_contract.py`)
4. **Tier 3 (Golden Eval)**: LLM-as-judge regression testing (`scripts/golden_eval.py`, offline tests in `scripts/test_golden_eval.py`)
5. **Tier 4 (Journal)**: Human-in-the-loop rollback tracking (`docs/reports/skill-feedback.md`)

Workflow: Edit -> `make skill-check` -> `make skill-eval` -> Merge -> Journal.
