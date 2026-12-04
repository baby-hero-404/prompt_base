# Implementation Map: Merge mattpocock/skills Methodology, Selected Skills, and Domain Packs

**Goal:** Assimilate `mattpocock/skills` engineering discipline, selected standalone skills, `docs/ai/GLOSSARY.md`, Non-Nesting enforcement, and optional `packs/` domain splitting into `prompt_base` while keeping `make verify` green after every phase.
**Tech Stack:** Markdown (`SKILL.md`, `AGENTS.md`), YAML (`agents/openai.yaml`), Python 3 (stdlib + PyYAML), GNU Make.

---

## Phase 1: Governance, Non-Nesting Gate, and Pack Toolchain

### Upgrade `AGENTS.md` Rules (Grilling R5, Non-Nesting, `fork_context=false`)
**Why:** Establishes the global behavioral contract before updating skills or scripts.
**Depends on:** None
**Files:**
- `AGENTS.md`

**Changes:**
- [x] Replace Rule R5's "ask at least 3 concrete questions" heuristic with the Grilling Protocol (resolve decision tree, failure modes, constraints, and `docs/ai/GLOSSARY.md` terms before mutating code)
- [x] Add the Non-Nesting Invariant rule (user-invoked skills may call model-invoked skills, never other user-invoked skills) and `fork_context=false` subagent context isolation requirement
- [x] Update Request Classifier slash-command examples to reflect new user-invoked skills (`/grill-me`, `/grill-with-docs`, `/handoff`, `/retro`, `/wait-what`)

**Verify:**
- [x] `python3 scripts/render_rules.py claude /tmp/test-claude.md` and `tests/install/test_render_rules.py` pass

### Fix Existing User-Invoked Nesting & Enforce Non-Nesting in `scripts/skill_contract.py`
**Why:** Turns Non-Nesting into a deterministic `[test]` gate without breaking existing skills (`enhance`, `build-skill`, `create-skill`, `create`).
**Depends on:** Upgrade `AGENTS.md` Rules
**Files:**
- `skills/enhance/SKILL.md`
- `skills/build-skill/SKILL.md`
- `skills/create-skill/SKILL.md`
- `skills/create/SKILL.md`
- `scripts/skill_contract.py`
- `tests/skills/test_skill_contract_non_nesting.py` (new)

**Changes:**
- [x] Refactor `skills/enhance/SKILL.md` to invoke the model-invoked cleanup chain (`code-cleanup`, `code-simplifier`, `dead-code-removal`, `test-hygiene`, `code-review`, `verification-before-completion`) instead of `/cleanup`
- [x] Refactor `skills/build-skill/SKILL.md` to reference `scripts/create_skill.py` and the model-invoked cleanup chain instead of `/create-skill` and `/cleanup`
- [x] Refactor `skills/create-skill/SKILL.md` line 22 (``Use `/build-skill` instead``) so it stops and informs the user without delegating via a nested slash command
- [x] Add Non-Nesting check to `scripts/skill_contract.py`: collect `disable-model-invocation: true` skills and reject imperative delegations (`<name> skill`, `/<name>`, and inline-backticked `` `/<name>` ``) to any other user-invoked skill while ignoring non-imperative descriptive mentions
- [x] Make `scripts/skill_contract.py` verify required links against core alone and core plus each individual pack. Include fixtures for a required cross-pack link (fail) and an explicitly optional pointer with a local fallback (pass).
- [x] Add unit tests using the legacy `skills/create-skill/SKILL.md` line 22 text (``Use `/build-skill` instead``) as a failing fixture, a descriptive-mention passing fixture, compliant non-nested skills, and failing core-to-pack mandatory references

**Verify:**
- [x] `python3 scripts/skill_contract.py` exits `0`
- [x] `python3 -m unittest tests/skills/test_skill_contract_non_nesting.py` passes

### Add `packs/` Support to Registry, Linter, Trigger Test, Archive, Scaffolder, and Installer
**Why:** Tooling must support `packs/<pack>/skills/`, preserve pack selections on automatic reinstalls, require positive legacy ownership evidence, and propagate `make skill-check` failures before any skill moves out of `skills/`.
**Depends on:** Fix Existing User-Invoked Nesting & Enforce Non-Nesting
**Files:**
- `Makefile`
- `scripts/generate_registry.py`
- `scripts/skill_lint.py`
- `scripts/trigger_test.py`
- `scripts/golden_eval.py` and `scripts/test_golden_eval.py`
- `scripts/checklist.py`
- `scripts/test_integration.py`
- `scripts/skill_usage.py`
- `scripts/skill_archive.py`
- `scripts/create_skill.py`
- `scripts/render_rules.py`
- `scripts/install.py`
- `tests/install/test_install.py`
- `tests/install/test_render_rules.py`

**Changes:**
- [x] Chain `Makefile` `skill-check` commands with `&&` in both branches so failures in `skill_lint.py` or `trigger_test.py` fail `make skill-check` and `make verify`
- [x] Update `scripts/generate_registry.py` to scan `skills/` (`"pack": "core"`) and `packs/pack-*/skills/` (`"pack": "<name>"`)
- [x] Update `scripts/skill_lint.py`, `scripts/checklist.py`, `scripts/test_integration.py`, `scripts/skill_usage.py`, `scripts/skill_archive.py`, and `scripts/create_skill.py` (`load_existing_skill_ids()`) to handle `packs/*/skills/` paths cleanly
- [x] Update golden evaluation lookup and coverage for pack paths. Add offline fixtures for lookup by ID, coverage without duplicates, golden tasks by ID, baseline lookup before the move and the existing missing-baseline behavior.
- [x] Update `scripts/render_rules.py` `rewrite_paths()` to rewrite `packs/pack-<name>/skills/` checkout paths to `{skills_dir}/` alongside `skills/`
- [x] Persist pack choices in `installed.json`: omitting `--packs` preserves them, `none` clears them, and an explicit list or `all` replaces them. In `legacy_migration_paths()`, identify legacy evidence before rewriting rules, verify the complete candidate tree, and report unverified directories without recording ownership.
- [x] Add `PACKS ?=` pass-through to `Makefile` `install-*` targets
- [x] Test that Make rejects unknown packs before copying shared files and records all three tool installs when invoked with `-j`.
- [x] Add `tests/install/test_install.py` and `tests/install/test_render_rules.py` cases for: core-only install, `PACKS=web` install followed by `scripts/create_skill.py` bare reinstall preserving `pack-web`, `PACKS=none` clearing recorded packs, unknown pack exit code `2`, first-run migration preserving an unrecorded same-name user skill (`python-best-practices`) on core-only and `PACKS=backend` installs, and `rewrite_paths()` on `packs/pack-*/skills/`
- [x] In a temporary home with a legacy marker, exercise a same-name user skill, a matching `SKILL.md` with an extra helper, and a modified helper. Snapshot directory contents before and after core-only install, selected install and reinstall. Assert skips and absence from the record. Add the positive case for a complete legacy copy under both selection modes. Update legacy fixtures that currently infer ownership from the name alone.
- [x] Verify that a legacy migration skips a symlinked skills directory even when its target contains a complete known tree.

**Verify:**
- [x] `make verify` passes with zero errors
- [x] Verify `make skill-check` returns non-zero when a temporary failing trigger fixture is evaluated even though `skill_contract.py` passes
- [x] Run `python3 scripts/test_golden_eval.py` against the offline fixtures; pack lookup, coverage and comparison to a pre-move revision pass without a live model call.

---

## Phase 2: Domain Pack Split (Blueprint 5)

### Move 15 Technology & Domain Skills into `packs/`
**Why:** Removes stack-specific syntax bloat from the default `skills/` install while preserving all pack skills and tests.
**Depends on:** Phase 1
**Files:**
- `packs/pack-web/skills/` (`react-nextjs-best-practices`, `ux-ui-pro-max`, `webapp-testing`, `webapp-audit`)
- `packs/pack-backend/skills/` (`nodejs-best-practices`, `python-best-practices`, `golang-best-practices`, `api-patterns`, `database-design`)
- `packs/pack-mobile/skills/` (`mobile-design`, `flutter-best-practices`, `flutter-flame-games`)
- `packs/pack-specialty/skills/` (`game-development`, `jupyter-notebooks`, `pdf-report-writing`)
- `packs/pack-specialty/skills/pdf-report-writing/SKILL.md` + `references/pdf-engines-and-qa.md`
- `packs/pack-web/skills/ux-ui-pro-max/SKILL.md` + `references/`
- `packs/pack-mobile/skills/mobile-design/SKILL.md`
- `skills/create/SKILL.md`
- `skills/app-builder/SKILL.md`
- `skills/app-builder/build-pipeline.md`
- `skills/architecture/SKILL.md`
- `tests/skills/test_pdf_report_scripts.py`
- `tests/install/test_install.py`

**Changes:**
- [x] `git mv` each of the 15 skill folders into its target `packs/pack-*/skills/` directory and add lightweight `pack.json` manifests
- [x] Update documented checkout paths inside moved skills (`pdf-report-writing`, `ux-ui-pro-max`, `mobile-design`) to `packs/pack-<pack>/skills/<skill>/...`
- [x] Keep `/create` and `app-builder` usable with core alone. In `mobile-design`, provide local steps for the final UI audit. In `ux-ui-pro-max`, provide local navigation and responsive-layout guidance. Mark pointers to the other pack as optional. Apply the same check to the Flame skill's pointer to `game-development`.
- [x] Update `tests/skills/test_pdf_report_scripts.py` script path to `packs/pack-specialty/skills/pdf-report-writing/scripts/...`
- [x] Add an install test verifying `pdf-report-writing` `SKILL.md` rewrites `python3 packs/pack-specialty/skills/pdf-report-writing/scripts/generate_pdf.py` to `python3 ~/.claude/skills/pdf-report-writing/scripts/generate_pdf.py` and the installed script executes cleanly
- [x] Regenerate `registry.min.json` via `make registry`

**Verify:**
- [x] `make verify` passes (all unit tests, lint, trigger precision/recall, contract, and audit)
- [x] `python3 packs/pack-specialty/skills/pdf-report-writing/scripts/generate_pdf.py --help` exits `0` in checkout, and the installed rewritten command runs cleanly inside the temp-home install test
- [x] Core-only install test confirms `/create` and `app-builder` install with zero packs and pass `scripts/skill_contract.py` with zero dangling references
- [x] Install `mobile` alone and `web` alone into separate temporary homes. Inspect the installed checklists and verify every required path resolves locally. Install both together and verify the optional pointers resolve. Run `make eval-coverage` and confirm the moved skill IDs each appear once.

---

## Phase 3: Ubiquitous Language (`docs/ai/GLOSSARY.md`)

### Add `GLOSSARY.md` Template and Integrate with Memory & Domain Skills
**Why:** Establishes a canonical project vocabulary to cut context verbosity and terminology drift.
**Depends on:** Phase 1
**Files:**
- `skills/init-memory/templates/GLOSSARY.md` (new)
- `skills/init-memory/SKILL.md`
- `skills/project-memory/SKILL.md`
- `skills/domain-modeling/SKILL.md` (new)
- `skills/wait-what/SKILL.md` (new)
- `skills/wait-what/agents/openai.yaml` (new)
- `tests/skills/trigger_cases.json`

**Changes:**
- [x] Create `skills/init-memory/templates/GLOSSARY.md` with `Term | Canonical Meaning | Code Symbol(s) | Anti-Synonyms / Notes`
- [x] Update `skills/init-memory/SKILL.md` Creation and Refresh modes to create/offer `docs/ai/GLOSSARY.md`
- [x] Update `skills/project-memory/SKILL.md` memory layer table and diagram to include `docs/ai/GLOSSARY.md`
- [x] Create `skills/domain-modeling/SKILL.md` (model-invoked) to validate new domain entities/events against `docs/ai/GLOSSARY.md`
- [x] Create `skills/wait-what/SKILL.md` (`disable-model-invocation: true`) + `agents/openai.yaml` to force plain-language re-explanation using `docs/ai/GLOSSARY.md`
- [x] Add trigger test cases for `domain-modeling` to `tests/skills/trigger_cases.json`

**Verify:**
- [x] `make registry && make verify` passes

---

## Phase 4: Core Methodology Upgrades

### Upgrade `code-review` to Two-Axis Parallel Execution (`fork_context=false`)
**Why:** Isolates Standards & Smells review from Spec Conformance verification while handling small fixes without OpenSpecs and single-agent environments cleanly.
**Depends on:** Phase 1
**Files:**
- `skills/code-review/SKILL.md`
- `skills/code-review/references/axis-prompts.md` (new)
- `skills/verification-before-completion/references/two-stage-review.md`
- `tests/skills/test_code_review_structure.py` (new)

**Changes:**
- [x] Dispatch two clean-context reviewers when available. Pass Axis B a bounded excerpt of the active OpenSpec or, for an unspecced fix, the relevant user request and referenced issue criteria.
- [x] When dispatch is unavailable, run both passes sequentially in the same agent context, attribute findings by axis, and disclose the reason in `sequential fallback: <reason>`.
- [x] Put Axis A and Axis B self-contained prompt templates into `skills/code-review/references/axis-prompts.md` to keep `SKILL.md` under 150 lines
- [x] Update `skills/verification-before-completion/references/two-stage-review.md` so parallel two-axis dispatch and two-stage review share consistent terminology
- [x] Add review fixtures for (1) a small fix with two user criteria and no OpenSpec, where the Axis B packet contains both criteria and excludes unrelated history, and (2) unavailable dispatch, where the expected report labels both passes and gives the fallback reason. Check the packet and report templates against these fixtures.

**Verify:**
- [x] `make skill-check` passes with zero warnings for `code-review` and `verification-before-completion`
- [x] `python3 -m unittest tests/skills/test_code_review_structure.py` passes

### Upgrade `openspec-authoring` & `subagent-driven-development` for Tracer-Bullet DAG Execution
**Why:** Replaces monolithic task lists with vertical, dependency-linked tracer-bullet chunks executed across clean subagent frontiers.
**Depends on:** Phase 1
**Files:**
- `skills/openspec-authoring/SKILL.md`
- `skills/openspec-authoring/references/extended-reference.md`
- `skills/subagent-driven-development/SKILL.md`

**Changes:**
- [x] Update `skills/openspec-authoring/references/extended-reference.md` (`tasks.md` section) to mandate vertical tracer-bullet chunks, explicit `Depends on:` DAG edges, and per-chunk verification seams
- [x] Update `skills/subagent-driven-development/SKILL.md` with dependency-frontier parallel execution, optional isolated git worktrees, and strict `fork_context=false` packet contracts

**Verify:**
- [x] `make skill-check` passes

### Upgrade `tdd-workflow`, `debug`, `architecture`, `architecture-audit`, `explore-codebase`, and `brainstorm`
**Why:** Incorporates Pocock's vertical TDD, 6-stage bug diagnosis, Ousterhout deep-module heuristics, and primary-source research discipline into existing skills without duplicating triggers.
**Depends on:** Phase 3
**Files:**
- `skills/tdd-workflow/SKILL.md`
- `skills/debug/SKILL.md`
- `skills/architecture/SKILL.md`
- `skills/architecture-audit/SKILL.md`
- `skills/explore-codebase/SKILL.md`
- `skills/brainstorm/SKILL.md`

**Changes:**
- [x] `tdd-workflow`: add vertical-slice tracer-bullet test loop and anti-mocking heuristics
- [x] `debug`: structure into the 6-stage gated protocol (failing feedback loop, minimize repro, hypothesize, instrument/telemetry, root-cause fix, regression immunity)
- [x] `architecture`: add Ousterhout deep-module criteria (capability-to-interface ratio, information hiding, clean seam boundaries)
- [x] `architecture-audit`: add shallow-module / leaky-boundary scan heuristics and optional structured HTML structural report guidance
- [x] `explore-codebase`: add primary-documentation citation discipline (`file:line` / authoritative source dossier)
- [x] `brainstorm`: clarify boundary with `/grill-me` (option generation versus decision-tree interrogation)

**Verify:**
- [x] `make skill-check` passes

---

## Phase 5: New High-Value Standalone Skills & Documentation Sync

### Add `grilling`, `/grill-me`, `/grill-with-docs`, `/handoff`, `/retro`, `pr`, and `writing-for-agents`
**Why:** Fills the remaining high-value methodological gaps from `docs/discovery/mattpocock-skills.md`.
**Depends on:** Phase 3, Phase 4
**Files:**
- `skills/grilling/SKILL.md` (new)
- `skills/grill-me/SKILL.md` + `skills/grill-me/agents/openai.yaml` (new)
- `skills/grill-with-docs/SKILL.md` + `skills/grill-with-docs/agents/openai.yaml` (new)
- `skills/handoff/SKILL.md` + `skills/handoff/agents/openai.yaml` (new)
- `skills/retro/SKILL.md` + `skills/retro/agents/openai.yaml` (new)
- `skills/pr/SKILL.md` (new)
- `skills/writing-for-agents/SKILL.md` (new)
- `skills/build-skill/SKILL.md`
- `tests/skills/trigger_cases.json`

**Changes:**
- [x] Author all 7 skills conforming to `skill_lint.py` (`reviewed:` today's date, `Use when` / `Triggers on`, body <= 150 lines) and `skill_contract.py` (Non-Nesting compliant)
- [x] Add `agents/openai.yaml` (`allow_implicit_invocation: false`) for `/grill-me`, `/grill-with-docs`, `/handoff`, `/retro`
- [x] Cross-link `writing-for-agents` inside `skills/build-skill/SKILL.md`
- [x] Add trigger evaluation cases for `grilling`, `pr`, and `writing-for-agents` to `tests/skills/trigger_cases.json`

**Verify:**
- [x] `make registry && make skill-check` passes with zero errors and trigger precision/recall >= 0.9

### Synchronize Documentation, Project Memory, and Final Verification
**Why:** Keeps `ARCHITECTURE.md`, `README.md`, and `docs/ai/` accurate and passes all gates (R9, R10, R11).
**Depends on:** Phase 2, Phase 3, Phase 4, Add `grilling`, `/grill-me`, `/grill-with-docs`, `/handoff`, `/retro`, `pr`, and `writing-for-agents`
**Files:**
- `ARCHITECTURE.md`
- `README.md`
- `docs/ai/PROFILE.md`
- `docs/ai/DOMAIN.md`
- `docs/ai/manifest.json`
- `registry.min.json`

**Changes:**
- [x] Update `ARCHITECTURE.md` skill counts, Core/Process vs `packs/` tables, and Critical File Dependencies (`packs/`, Non-Nesting contract, `GLOSSARY.md`)
- [x] Update `README.md` with `PACKS=...` install instructions, updated skill catalog, and link to `docs/discovery/mattpocock-skills.md`
- [x] Update `docs/ai/PROFILE.md` and `docs/ai/DOMAIN.md`, then run `python3 tools/memory_stale.py --root . --update`
- [x] Run `make registry && make verify`

**Verify:**
- [x] `make verify` exits `0`
- [x] `python3 tools/memory_stale.py --root .` reports fresh

