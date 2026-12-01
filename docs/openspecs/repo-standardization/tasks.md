# Implementation Map: Standardize the repo on Agent Skills

**Goal:** One rules source, skills as the only knowledge and procedure format, documented install paths, no leftovers.
**Tech Stack:** Markdown, Python 3 standard library, GNU Make.

---

## Phase 1: Tooling prerequisites

### Run every test suite in `make test`
**Why:** 149 memory engine tests are not gated today; later phases touch scripts they cover.
**Files:** `Makefile`
**Changes:**
- [x] Add `python3 -m unittest discover -s tools/tests -p "test_*.py"` to `test` (`tests/install` is added in Phase 4 with its first test)
**Verify:**
- [x] `make test` reports the tools suite (149 tests) and passes

### Make skill tooling independent of `global_workflows/` and persona agents
**Why:** Phases 2–3 remove both; tooling must not fail when they are gone.
**Depends on:** previous chunk
**Files:** `scripts/skill_usage.py`, `scripts/skill_archive.py`, `scripts/checklist.py`, `scripts/test_integration.py`, `scripts/generate_registry.py`, `tests/skills/test_skill_usage.py`
**Changes:**
- [x] `skill_usage.py`: slash `command` events for skill names count as uses (workflow inventory is dropped in Phase 2, when `global_workflows/` goes)
- [x] `skill_archive.py`: move `evals/golden/<name>/` on archive/restore (no Agents section was already tolerated; `RULE_FILES` → `AGENTS.md` moves to Phase 4)
- [x] `checklist.py`, `test_integration.py`: stop requiring `global_workflows/`; registry agents may be empty
- [x] Tests: slash run counted as skill use, non-skill slash ignored, eval moves on archive and back on restore (3 new; `tests/skills` 51 → 54; registry already handled no agents)
**Verify:**
- [x] `make verify` passes

## Phase 2: Workflows → skills

### Convert 11 workflows
**Why:** Skills are the current format in all three tools.
**Depends on:** Phase 1
**Files:** `global_workflows/{brainstorm,build-skill,cleanup,create,create-skill,debug,deploy,enhance,init-context,init-memory,record-decision}.md` → `skills/<name>/SKILL.md` + `skills/<name>/agents/openai.yaml`
**Changes:**
- [x] `git mv`; frontmatter `name`, lint-compliant description ("Use when the user runs /<name> … Only on explicit request."), `disable-model-invocation: true`
- [x] Replace `registry.min.json` grep steps in `build-skill` / `create-skill` with repo-local `make registry` only where they maintain this repo
**Verify:**
- [x] `make registry && make skill-check` pass; trigger tests unaffected (no `Triggers on` in these)

### Archive 8 thin workflows
**Files:** `global_workflows/{deep-solve,orchestrate,plan,restructure,review,status,test,ux-ui-pro}.md` → `archive/workflows/`
**Changes:**
- [x] `git mv`; remove `global_workflows/`
- [x] Update references: `AGENTS.md` classifier, `skills/plan-writing`, `skills/rule-enforcement`, `skills/python-best-practices/references/testing-and-tooling.md`, `skills/testing-patterns/references/extended-reference.md`, `projects/_template/rules/README.md` (check each hit; skip path matches like `src/test`)
**Verify:**
- [x] `grep -rn "/\(plan\|review\|test\|status\|orchestrate\|deep-solve\|restructure\|ux-ui-pro\)\b"` over installable files shows only path matches
- [x] `make verify` passes

## Phase 3: Persona agents

### Remove agent references, then archive
**Depends on:** Phase 2 (`create` is a skill now)
**Files:** `skills/app-builder/SKILL.md`, `skills/app-builder/agent-coordination.md`, `skills/app-builder/templates/nuxt-app/TEMPLATE.md`, `skills/create/SKILL.md`, `agents/*.md` → `archive/agents/`, `agents/.gitkeep`
**Changes:**
- [x] Rewrite delegation in terms of built-in subagents (Plan, Explore, general-purpose) where the tool has them, inline steps otherwise
- [x] `make agent-archive AGENT=…` for the 4 agents
**Verify:**
- [x] No installable file names an archived agent; `make verify` passes

## Phase 4: Single rules source

### `AGENTS.md` as source, render per tool
**Depends on:** Phases 2–3 (Layout no longer lists workflows or agents)
**Files:** `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` (delete), `scripts/render_rules.py`, `tests/install/test_render_rules.py`
**Changes:**
- [x] `AGENTS.md`: neutral title, tool-neutral Layout block with markers; drop Workflows/Registry/Agents rows and the Agents section; remove "grep registry" (How to work step 2, Context hygiene line); classifier examples use kept commands
- [x] `CLAUDE.md` → `@AGENTS.md`; delete `GEMINI.md`
- [x] `render_rules.py claude|gemini|codex <rules-file>` (standard library): writes the marked block, keeps text outside it, backs up an unmarked file once, inserts `~/.agents/personal.md` when present
- [x] `docs/personal-template.md`
- [x] Tests: each target renders its title and paths with identical Rules text; text outside the block survives; personal file present / absent; broken markers fail without writing; missing Layout marker fails; unknown target fails
- [x] Add `python3 -m unittest discover -s tests/install -p "test_*.py"` to `make test`
**Verify:**
- [x] `make verify` passes

## Phase 5: Installer

### Documented paths, rendered rules, ownership record
**Depends on:** Phase 4
**Files:** `Makefile`, `scripts/install.py` (new), `scripts/render_rules.py`, `tests/install/test_install.py` (new); removed `install.manifest.json`, `scripts/install_manifest.py`, `scripts/cleanup.sh`
**Changes:**
- [x] Replace every `rm -rf ~/.<tool>/{skills,agents,…}` with removal of owned paths only (`~/.agents/prompt_base/installed.json`; first-run fallback per design.md)
- [x] Blanket copy replaced: only `skills/` (and `agents/` for Claude) are copied; rules block rendered per target
- [x] Tests: install into a temp `HOME` that already has a user skill, a user agent and user text in `CLAUDE.md`: all survive install and reinstall; a skill dropped from the repo is removed on reinstall
- [x] Claude: drop `global_workflows` and `commands` linking, keep dangling-link cleanup once
- [x] Gemini: drop `global_workflows` move; remove `~/.gemini/config/global_workflows`
- [x] Codex: skills → `~/.agents/skills` (replace only names this repo owns), remove `~/.codex/skills`
- [x] `.md` path rewrite uses `render_rules.SKILLS_DIRS` (Codex → `~/.agents/skills`)
- [x] First run removes `~/.codex/settings.json` only when byte-identical to the repo's `settings.json`; untracked local files (`.env`, `.tmp/`, `.tokensave/`, `.claude/`) are never touched
**Verify:**
- [x] Dry run into a temp `HOME` (`HOME=$(mktemp -d) make install`) gives the expected tree, rules rendered, no `global_workflows`, no registry
- [x] Legacy simulation: previous commit's `make install` into a temp `HOME`, then the new one: old copies removed, user skill / transcript folder / own workflow kept, rules backed up
- [x] `make verify` passes

## Phase 6: Docs, memory, leftovers

**Files:** `skills/makefile-standards/**` (translate to English), `README.md`, `ARCHITECTURE.md`, `docs/components.md`, `docs/skills-guide.md`, `docs/quality-gates-summary.md`, `docs/ai/PROFILE.md`, `docs/ai/DOMAIN.md`, `docs/ai/manifest.json`, `scripts/refactor_skills.py` (delete), `evals/golden/readme-generator/` (archive)
**Changes:**
- [x] Describe the model for end users: global framework (rules, skills, optional subagents, optional `~/.agents/personal.md`) vs per-project memory (`/init-memory`), install paths, what install touches
- [x] DOMAIN invariants: replace "symmetrical rules" with "AGENTS.md is the single rules source"; install targets updated
- [x] `python3 tools/memory_stale.py --root . --update` (triggers: `install.manifest.json` → `scripts/install.py`)
- [x] `makefile-standards` translated; `scripts/refactor_skills.py` deleted; `evals/golden/readme-generator/` → `archive/skills/readme-generator/evals/`; README drops the RTK `curl | sh` snippet (archived skill, contradicts R3)
**Verify:**
- [x] Grep gate: no `global_workflows`, `GEMINI.md` (as a repo file), archived agent or removed slash command in installable files
- [x] `make verify` passes; `make skill-usage` renders

## Phase 7: Finish
- [x] `/cleanup` on the change set
- [x] Deep review fixes: `/init-memory` templates moved `projects/_template/` → `skills/init-memory/templates/` (installed with the skill; legacy cleanup maps the old copy); backticked `skills/...` paths rewritten to the installed folder; `/deploy` gets an explicit confirmation step; `personal.md` containing markers is refused; `create-skill`/`build-skill` install notes corrected
- [ ] Report; user runs `make install`, then checks `/brainstorm` in Claude, a skill in Antigravity, `$brainstorm` in Codex

---

## Rollback Plan
- [ ] Every move is a `git mv`; `git checkout -- . && git clean -fd docs/openspecs/repo-standardization scripts/render_rules.py tests/install` restores the repo (ask before running).
- [ ] Installed copies change only on `make install`; reinstalling from the previous commit restores them.
