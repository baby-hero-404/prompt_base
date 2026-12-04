# Proposal: Merge mattpocock/skills Methodology, Selected Skills, and Domain Packs

## Problem
`prompt_base` already provides strong runtime governance (Rules R1–R4, `tools/verify_gate.py` Stop hook, ownership-based `scripts/install.py`, and `docs/ai/` persistent memory), but exhibits four structural gaps documented in `docs/discovery/mattpocock-skills.md`:

1. **Superficial alignment before coding:** Rule R5 requires "at least 3 concrete questions", which agents often satisfy with trivial prompts rather than systematically walking the decision tree and edge cases.
2. **Missing Ubiquitous Language:** `docs/ai/DOMAIN.md` stores invariants, but projects lack a canonical terminology glossary (`GLOSSARY.md`) to prevent descriptive sprawl and lexical drift.
3. **Single-pass self-review and monolithic task planning:** `skills/code-review/SKILL.md` evaluates diff scope and code quality in one pass instead of context-isolated parallel axes, and `skills/openspec-authoring/` lacks explicit tracer-bullet DAG decomposition.
4. **Prompt boot-context bloat from bundled technology skills:** Shipping 15 language, framework, and domain-syntax skills inside `skills/` inflates every session's always-loaded skill descriptions even when a project uses only one stack.

## Goal
Synthesize `mattpocock/skills` engineering methodology and high-value missing skills into `prompt_base`'s governed architecture, add a canonical `docs/ai/GLOSSARY.md` memory layer, enforce non-nesting and `fork_context=false` subagent isolation, and extract language/framework syntax skills into optional installable `packs/`.

## Success
- Non-trivial requests undergo decision-tree alignment (Grilling Protocol) and terminology verification (`docs/ai/GLOSSARY.md`) before code mutation.
- `code-review` checks standards and conformance against the active OpenSpec or the user's request. It reports whether those checks ran in separate agents or sequentially in the same context.
- Each optional pack works with core alone. `make skill-eval` and `make eval-coverage` discover the moved skills by their existing names.
- No user-invoked skill invokes another user-invoked skill (verified mechanically by `scripts/skill_contract.py`).

## Assumptions
- `docs/discovery/mattpocock-skills.md` is the authoritative specification source for this merge (no upstream clone of `mattpocock/skills` is required before implementation).
- Supported assistants (Claude Code, Antigravity, Codex CLI) continue using the Agent Skills (`SKILL.md`) format and `AGENTS.md` single-source rendering via `scripts/render_rules.py`.
- Existing user-local installs remain protected by the ownership record (`~/.agents/prompt_base/installed.json`) when packs are enabled or disabled.

## Decisions (user, 2026-12-04)
| Topic | Decision | Rationale |
|---|---|---|
| Scope | Core methodology merge + selected standalone skills + Blueprint 5 (`packs/` split) | Combines Pocock's methodological rigor and zero-bloat core with `prompt_base` hooks and safety rules. |
| Overlap strategy | Upgrade existing `prompt_base` skills in place; add only genuinely missing skills | Prevents duplicate/colliding triggers and preserves existing `make skill-check` coverage. |
| Ubiquitous Language | Add `docs/ai/GLOSSARY.md` managed by `/init-memory`, `project-memory`, and `grilling` | Aligns with `docs/ai/` agent-neutral storage and avoids scattering memory files at repo root. |
| Source & Non-Nesting | Derive specs from `docs/discovery/mattpocock-skills.md`; enforce Non-Nesting mechanically in `scripts/skill_contract.py` | Keeps execution self-contained and turns an advisory invariant into a deterministic `[test]` gate. |

## Trade-offs
- **Gain:** Smaller default skill-description footprint in `skills/`, stronger pre-code alignment, parallel context-isolated code reviews, tracer-bullet OpenSpec tasks, and mechanical non-nesting enforcement.
- **Lose / Risk:** Moving 15 technology skills into `packs/` changes default `make install` behavior for users who expect every language skill without specifying `PACKS=...` (mitigated by clear `Makefile` documentation, migration notes in `README.md` and `ARCHITECTURE.md`, and preserving any user's previously chosen `PACKS` across automatic reinstalls). Adding 9 new skills partially offsets description-token savings unless descriptions stay concise.
- **Complexity:** `scripts/install.py`, `scripts/generate_registry.py`, `scripts/skill_lint.py`, `scripts/skill_contract.py`, `scripts/trigger_test.py`, and `scripts/checklist.py` must become pack-aware.

## Non-goals
- Replacing `docs/openspecs/` with GitHub Issues or Linear as the primary spec store (tracer-bullet decomposition lives in `openspec-authoring` `tasks.md`).
- Replacing `prompt_base` hard safety rules (R1–R4), `tools/verify_gate.py`, or `tools/memory_invariants.py` with soft prompt-only instructions.
- Achieving 100% 1-to-1 catalog parity with low-value or redundant Pocock skills (`ask-matt`, `setup-matt-pocock-skills`, `triage`, `wayfinder`, `teach`, `prototype`, `to-questionnaire`, `wizard`).

## Out of Scope
- Fetching or mirroring `github.com/mattpocock/skills` upstream files at build time.
- Distributing packs as external npm packages (`npx skills`) or Claude Code Marketplace plugins (separate packaging spec).
- Modifying the SQLite-vec / FTS5 embedding schema in `tools/memory_compact.py` and `tools/memory_recall.py`.

## Impact

### Components
- Global rules (`AGENTS.md`)
- Skill quality & install toolchain (`scripts/`, `Makefile`, `tests/`)
- Project memory templates & skills (`skills/init-memory/`, `skills/project-memory/`)
- Upgraded existing core skills (`brainstorm`, `openspec-authoring`, `code-review`, `architecture`, `architecture-audit`, `debug`, `tdd-workflow`, `subagent-driven-development`, `enhance`, `build-skill`, `create-skill`, `explore-codebase`)
- New core skills (`grilling`, `grill-me`, `grill-with-docs`, `domain-modeling`, `wait-what`, `handoff`, `retro`, `pr`, `writing-for-agents`)
- Optional domain packs (`packs/pack-web/`, `packs/pack-backend/`, `packs/pack-mobile/`, `packs/pack-specialty/`)
- Documentation (`ARCHITECTURE.md`, `README.md`, `docs/ai/`)

### Files
- Modified: `AGENTS.md`, `ARCHITECTURE.md`, `README.md`, `Makefile`, `registry.min.json`, `docs/ai/PROFILE.md`, `docs/ai/DOMAIN.md`, `docs/ai/manifest.json`
- Modified scripts & tests: `scripts/install.py`, `scripts/render_rules.py`, `scripts/create_skill.py`, `scripts/golden_eval.py`, `scripts/test_golden_eval.py`, `scripts/skill_usage.py`, `tests/install/test_render_rules.py`, `scripts/generate_registry.py`, `scripts/skill_lint.py`, `scripts/skill_contract.py`, `scripts/trigger_test.py`, `scripts/checklist.py`, `scripts/test_integration.py`, `scripts/skill_archive.py`, `tests/skills/trigger_cases.json`, `tests/install/test_install.py`
- Modified existing skills: `skills/init-memory/SKILL.md`, `skills/project-memory/SKILL.md`, `skills/openspec-authoring/SKILL.md`, `skills/openspec-authoring/references/extended-reference.md`, `skills/code-review/SKILL.md`, `skills/verification-before-completion/references/two-stage-review.md`, `skills/architecture/SKILL.md`, `skills/architecture-audit/SKILL.md`, `skills/debug/SKILL.md`, `skills/tdd-workflow/SKILL.md`, `skills/subagent-driven-development/SKILL.md`, `skills/enhance/SKILL.md`, `skills/build-skill/SKILL.md`, `skills/create-skill/SKILL.md`, `skills/app-builder/SKILL.md`, `skills/app-builder/build-pipeline.md`, `skills/explore-codebase/SKILL.md`, `skills/brainstorm/SKILL.md`
- Created templates/skills: `skills/init-memory/templates/GLOSSARY.md`, `skills/grilling/`, `skills/grill-me/`, `skills/grill-with-docs/`, `skills/domain-modeling/`, `skills/wait-what/`, `skills/handoff/`, `skills/retro/`, `skills/pr/`, `skills/writing-for-agents/`
- Moved (`git mv`) to `packs/`: 15 technology/domain skills across `packs/pack-web/`, `packs/pack-backend/`, `packs/pack-mobile/`, `packs/pack-specialty/`

### Public API
`scripts/install.py` accepts `--packs`, exposed through `PACKS` on the Make install targets. Repository checks and evaluations discover all shipped packs regardless of the local install selection.

### Migration
Users running `make install` for the first time receive core methodology skills by default and pass `PACKS=web,backend,mobile,specialty` (or `PACKS=all`) to opt into domain packs. Selected packs are persisted in `~/.agents/prompt_base/installed.json`, so subsequent bare `make install` runs (including automatic reinstalls triggered by `scripts/create_skill.py`) preserve the user's selected packs until explicitly changed with `PACKS=...` or `PACKS=none`. On first migration, a legacy footprint identifies candidate skills. Only a complete match to a known shipped tree permits replacement or removal of an unrecorded skill. A customized or unverifiable copy stays in place and is reported for manual review.

### Backward Compatibility
- Existing slash commands (`/brainstorm`, `/debug`, `/enhance`, `/cleanup`, `/init-memory`, `/init-context`, `/record-decision`, `/build-skill`, `/create-skill`, `/deploy`, `/create`) remain valid; `/create` and `app-builder` stay in core `skills/` and remain functional on a core-only install (using pack skills optionally when installed).
- Projects with existing `docs/ai/` without `GLOSSARY.md` continue working; `/init-memory` refresh mode offers to add `docs/ai/GLOSSARY.md`.

