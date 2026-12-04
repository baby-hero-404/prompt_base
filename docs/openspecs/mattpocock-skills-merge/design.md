# Design: Merge mattpocock/skills Methodology, Selected Skills, and Domain Packs

## Key Decisions
- **Decision:** Introduce a shared `grilling` model-invoked primitive plus `/grill-me` and `/grill-with-docs` user-invoked skills, and upgrade `AGENTS.md` Rule R5 to the Grilling Protocol.
- **Reason:** Rule R5's "ask 3+ questions" heuristic invites superficial compliance. Separating `grilling` (reusable Socratic decision-tree logic) from `/grill-me` (general alignment) and `/grill-with-docs` (alignment paired with `docs/ai/` updates) obeys the Non-Nesting Invariant without duplicating interview rules.

- **Decision:** Store Ubiquitous Language in `docs/ai/GLOSSARY.md` (templated by `/init-memory`, documented in `skills/project-memory/SKILL.md`, and enforced by `domain-modeling`, `/grill-with-docs`, and `/wait-what`).
- **Reason:** Keeps all agent-neutral project intelligence inside `docs/ai/` rather than cluttering target repository roots, and keeps `docs/ai/DOMAIN.md` focused on invariant rules (`tools/memory_invariants.py` injects `DOMAIN.md` on prompt submit, so keeping terminology in `GLOSSARY.md` prevents bloating the 10-turn invariant payload).

- **Decision:** Evolve `skills/code-review/SKILL.md` into a Two-Axis Parallel Execution orchestrator (Axis A: Standards & Smells; Axis B: Spec Conformance) with strict `fork_context=false`, explicit handling when no OpenSpec exists, and sequential two-pass fallback when subagent dispatch is unavailable; harmonize `skills/verification-before-completion/references/two-stage-review.md`.
- **Reason:** Running Standards/Smells and Spec Conformance in separate context-isolated subagents prevents formatting or style debates from crowding out missing-requirement checks, while preserving `code-review` as the single pre-commit diff review skill across small fixes (no OpenSpec) and single-agent environments.

- **Decision:** Add tracer-bullet DAG decomposition (`Depends on:` and vertical verification seams) to `skills/openspec-authoring/references/extended-reference.md` (`tasks.md`) and dependency-frontier parallel execution with optional git worktrees to `skills/subagent-driven-development/SKILL.md`, instead of creating separate `to-spec`, `to-tickets`, `implement`, and `implement-spec` skills.
- **Reason:** Preserves `docs/openspecs/<task>/` as the sole planning contract and avoids multiplying overlapping workflow skills.

- **Decision:** Partition the 15 pure technology/domain skills out of `skills/` into four optional packs under `packs/<pack-name>/skills/`, keeping `app-builder` and `/create` in core `skills/` as pack-aware orchestrators.
- **Reason:** Reduces default always-loaded skill descriptions in `skills/` while keeping `/create` functional out of the box and preserving `make install` ownership safety.

- **Decision:** Enforce the Non-Nesting Invariant mechanically in `scripts/skill_contract.py` (including inline-backticked `` `/<name>` `` invocations) and refactor `enhance`, `build-skill`, and `create-skill` to remove nested user-invoked delegations.
- **Reason:** Advisory prose rules drift over time; a deterministic check in `make skill-check` (chained with `&&` in `Makefile` so failures propagate) guarantees user-invoked orchestrators never nest other user-invoked orchestrators.

## Approach
Execute the merge in five dependency-ordered phases so `make verify` stays green at the end of each phase:
1. **Governance & Toolchain Prerequisites:** Update `AGENTS.md` (R5 Grilling Protocol, Non-Nesting Invariant, `fork_context=false`), refactor existing user-invoked nesting in `enhance`, `build-skill`, and `create-skill`, add the Non-Nesting check to `scripts/skill_contract.py`, fix `Makefile` `skill-check` error propagation (`&&`), and add `packs/` support plus ownership-safe legacy/pack-persistence logic to `scripts/generate_registry.py`, `scripts/install.py`, `scripts/render_rules.py`, `scripts/create_skill.py`, `scripts/skill_lint.py`, `scripts/trigger_test.py`, `scripts/golden_eval.py`, `scripts/checklist.py`, `scripts/test_integration.py`, `scripts/skill_archive.py`, and `Makefile`.
2. **Domain Pack Split (Blueprint 5):** Move the 15 technology/domain skills into `packs/pack-{web,backend,mobile,specialty}/skills/`, update documented checkout paths (`packs/pack-.../skills/...`) inside moved skills (`pdf-report-writing`, `ux-ui-pro-max`, `mobile-design`), update `app-builder` and `architecture` pack annotations, and verify both checkout and installed command execution plus `create`/core-only behavior.
3. **Ubiquitous Language (`docs/ai/GLOSSARY.md`):** Add `skills/init-memory/templates/GLOSSARY.md`, update `init-memory` and `project-memory`, and add `domain-modeling` and `/wait-what`.
4. **Core Methodology Upgrades:** Upgrade `code-review` (two-axis parallel `fork_context=false`), `verification-before-completion/references/two-stage-review.md`, `openspec-authoring` (tracer-bullet `tasks.md`), `subagent-driven-development` (dependency-frontier parallel worktrees + `fork_context=false`), `tdd-workflow`, `debug` (6-stage protocol), `architecture` & `architecture-audit` (Ousterhout deep modules), `explore-codebase`, and `brainstorm`.
5. **New High-Value Standalone Skills & Docs Sync:** Add `grilling`, `/grill-me`, `/grill-with-docs`, `/handoff`, `/retro`, `pr`, and `writing-for-agents`; update `tests/skills/trigger_cases.json`, `ARCHITECTURE.md`, `README.md`, `docs/ai/`, and run `make registry && make verify`.

## Alternatives Considered
- **Port all ~23 `mattpocock/skills` as separate new folders alongside existing skills:** Rejected; creates severe trigger collisions (`tdd` vs `tdd-workflow`, `diagnosing-bugs` vs `debug`, `to-spec` vs `openspec-authoring`, `codebase-design` vs `architecture`) and adds ~2,000+ description tokens to Antigravity boot context.
- **Move `app-builder` into `packs/pack-specialty/`:** Rejected; `/create` is a documented core slash command in `AGENTS.md` and `ARCHITECTURE.md` that delegates to `app-builder`. Keeping `app-builder` in `skills/` as a pack-aware orchestrator avoids dangling core references.
- **Put `GLOSSARY.md` at repository root in target projects:** Rejected by user decision; `docs/ai/GLOSSARY.md` keeps all agent-facing project memory under `docs/ai/` consistently.

## Architecture
```mermaid
flowchart TD
    R["AGENTS.md (R5 Grilling, Non-Nesting, fork_context=false)"] --> Core["skills/ (Core Methodology & Meta-Skills)"]
    Packs["packs/pack-{web,backend,mobile,specialty}/skills/"] -->|PACKS=... make install| Inst["scripts/install.py"]
    Core --> Inst
    Inst --> Targets["~/.claude/skills, ~/.gemini/config/skills, ~/.agents/skills"]
    subgraph InvocationLayers ["Non-Nesting Invariant (enforced by skill_contract.py)"]
        UI["User-Invoked Skills (disable-model-invocation: true)"] -->|allowed| MI["Model-Invoked Skills"]
        UI -.->|prohibited| UI
        MI -.->|prohibited| UI
    end
```

## Skill Assimilation & Pack Mapping

### Upgraded Existing Core Skills (12)
| Existing Skill | Source Concept(s) Merged | Key Structural Change |
|---|---|---|
| `openspec-authoring` | `to-spec`, `to-tickets` | Add tracer-bullet task sizing, `Depends on:` DAG links, and vertical verification seams in `references/extended-reference.md`. |
| `code-review` | Two-Axis Parallel `code-review` | Orchestrate Subagent A (Standards, Smells, Diff Scope) and Subagent B (Spec Conformance against `docs/openspecs/`) in parallel with `fork_context=false`, then consolidate. |
| `verification-before-completion` | Two-axis alignment | Harmonize `references/two-stage-review.md` to support parallel axis execution with `fork_context=false`. |
| `subagent-driven-development` | `implement`, `implement-spec` | Add dependency-frontier parallel batching, optional isolated git worktrees, and strict `fork_context=false` task packets. |
| `tdd-workflow` | `tdd` | Add vertical-slice tracer-bullet test cadence and anti-mocking heuristics. |
| `debug` | `diagnosing-bugs` | Enforce 6-stage gated protocol: red feedback loop, minimize repro, hypothesize, instrument/telemetry, root-cause fix, regression immunity. |
| `architecture` | `codebase-design` | Add Ousterhout deep-module principles (interface-to-implementation ratio, information hiding, clean seam boundaries). |
| `architecture-audit` | `improve-codebase-architecture` | Expand shallow-module and leaky-abstraction heuristics plus optional structured refactoring report. |
| `init-memory` | `GLOSSARY.md` bootstrap | Add `templates/GLOSSARY.md`; create/refresh `docs/ai/GLOSSARY.md` in Creation and Refresh modes. |
| `project-memory` | Ubiquitous Language layer | Document `docs/ai/GLOSSARY.md` in memory layers table and structure diagram. |
| `enhance` | `implement`, Non-Nesting | Use tracer-bullet incremental order; invoke model-invoked cleanup sequence directly instead of `/cleanup`. |
| `build-skill` / `create-skill` | `writing-for-agents`, Non-Nesting | Align skill authoring guidance with token-efficient structure; replace nested `/create-skill`, `/cleanup`, and `/build-skill` instructions with script calls, model-invoked steps, or explicit stop-and-inform-user guidance. |

*(Also update `brainstorm` to clarify boundary with `/grill-me`, and `explore-codebase` to emphasize primary-source citation discipline from `research`.)*

### New Core Skills Added (9)
| Skill | Invocation Layer | Purpose |
|---|---|---|
| `grilling` | Model-invoked | Shared Socratic decision-tree interview primitive (probes edge cases, failure modes, constraints, domain terms). |
| `grill-me` | User-invoked (`disable-model-invocation: true`) | General decision-tree alignment interview before acting on any proposal or plan; invokes `grilling`. |
| `grill-with-docs` | User-invoked (`disable-model-invocation: true`) | Engineering alignment interview grounded in `docs/ai/DOMAIN.md`, `docs/ai/GLOSSARY.md`, and ADRs; invokes `grilling` and `domain-modeling`. |
| `domain-modeling` | Model-invoked | Challenges new terms against `docs/ai/GLOSSARY.md`, prevents synonymous sprawl, and preserves ADR/glossary alignment. |
| `wait-what` | User-invoked (`disable-model-invocation: true`) | Context recovery trigger; forces plain-language re-explanation grounded in `docs/ai/GLOSSARY.md`. |
| `handoff` | User-invoked (`disable-model-invocation: true`) | Session compaction producing a dense, structured resume packet (`docs/ai/archive/` or stdout) for zero-loss handoff. |
| `retro` | User-invoked (`disable-model-invocation: true`) | Post-session operational audit ranking environment friction, stale docs, weak tests, and tooling gaps by severity. |
| `pr` | Model-invoked | Pull Request description standard: clarifying visual, before/after verification evidence, blast radius, one-way vs two-way door risk. |
| `writing-for-agents` | Model-invoked | Meta-authoring rules for `AGENTS.md`, `SKILL.md`, and pointers optimized for progressive disclosure and BPE token efficiency. |

### Domain Pack Split (`packs/`) (15 Skills Moved via `git mv`)
| Pack | Moved Skills |
|---|---|
| `packs/pack-web/skills/` | `react-nextjs-best-practices`, `ux-ui-pro-max`, `webapp-testing`, `webapp-audit` |
| `packs/pack-backend/skills/` | `nodejs-best-practices`, `python-best-practices`, `golang-best-practices`, `api-patterns`, `database-design` |
| `packs/pack-mobile/skills/` | `mobile-design`, `flutter-best-practices`, `flutter-flame-games` |
| `packs/pack-specialty/skills/` | `game-development`, `jupyter-notebooks`, `pdf-report-writing` |

## Interfaces & Contracts
- **`packs/` Layout:** Each pack lives at `packs/pack-<name>/skills/<skill-name>/SKILL.md`, optionally accompanied by `pack.json` (metadata: name, description, default=false).
- **Installer CLI (`scripts/install.py` & `Makefile`) & Persistent Pack Selection:**
  - `~/.agents/prompt_base/installed.json` records `"packs": [...]` (active pack list alongside `"tools"` written paths).
  - `--packs` omitted (e.g., bare `make install`, or automatic reinstall triggered by `scripts/create_skill.py`): **preserves** the recorded `packs` selection in `installed.json` (defaulting to `[]` only on initial install when no prior `packs` selection exists).
  - `--packs none` (or `PACKS=none`): clears the recorded pack selection to `[]` and removes previously recorded pack skills.
  - `--packs <comma-list|all>` (e.g., `make install PACKS=web,backend` or `PACKS=all`): validates pack names (exits `2` on unknown pack before writing anything), replaces the recorded selection, installs `skills/` plus selected `packs/pack-<p>/skills/`, and removes any unselected recorded pack skills. The Make entry point validates the same list before copying shared runtime files and runs the three tool installers in order so each can update the shared record.
  - `scripts/create_skill.py` checks `packs/*/skills/` in `load_existing_skill_ids()` to prevent name collisions, and its post-scaffold `make install` call inherits the preserved pack selection automatically.
- **Positive Legacy Ownership (`scripts/install.py` `legacy_migration_paths()`):**
  - On the first install for a tool with no ownership entry, identify legacy candidates before writing the new rules block. A legacy home marker may identify an installation, but cannot establish ownership of any individual skill.
  - Remove or replace an unrecorded skill only when a legacy footprint is present **and** its entire directory matches a known Prompt Base version (shipped, archived, or moved). Compare relative paths, entry types and file contents, allowing the known path rendering for that tool. Reject symlinks without following them. Extra, missing, changed or unverifiable entries preserve the entire directory, including on deselection. Report the skipped path and keep it out of the ownership record. An old version for which no reference tree is available takes the same preservation path.
- **Pack-Aware Path Rewriting (`scripts/render_rules.py` `rewrite_paths()`):**
  - `rewrite_paths(text, skills_dir)` rewrites both core `skills/` and pack checkout paths (`packs/pack-<name>/skills/`) to `{skills_dir}/` for `python3 <prefix>/...`, `python <prefix>/...`, and backticked `` `<prefix>/(?!<)` `` references.
  - Inside `packs/`, documented script commands and cross-skill paths (`pdf-report-writing`, `ux-ui-pro-max`, `mobile-design`) use `packs/pack-<pack>/skills/<skill>/...` so commands execute verbatim in a repo checkout and rewrite cleanly to `~/.claude/skills/...`, `~/.gemini/config/skills/...`, or `~/.agents/skills/...` upon install.
- **Registry (`registry.min.json`):** `scripts/generate_registry.py` includes `skills/` and `packs/*/skills/`, recording `"pack": "<pack-name>"` (or `"core"` for `skills/`) and exact repo-relative `"path"` (`skills/<name>` or `packs/pack-<p>/skills/<name>`).
- **Golden evaluation:** `find_skill_dir()` and `coverage()` resolve core and pack skills by the same stable skill ID. Golden tasks remain in `evals/golden/<id>/`. For a comparison across the move, resolve the baseline at its Git revision, including the former `skills/<id>/SKILL.md` path. Keep the existing missing-baseline `UNVERIFIED` result when neither path exists.
- **Non-Nesting Contract (`scripts/skill_contract.py`):**
  - Collect `user_invoked = {name for skill with disable-model-invocation: true}`.
  - For every `SKILL.md` (in `skills/` and `packs/*/skills/`), after stripping fenced code blocks and `<!-- contract:ignore -->...<!-- /contract:ignore -->` blocks:
    - Detect `<name> skill` references and slash invocations matching ``(?:^|[\s`(])\/([a-z0-9-]+)(?=[\s`),.;:!?]|$)`` (which catches inline-backticked invocations such as ``Use `/build-skill` instead``) where `<name>` is in `user_invoked` and `<name> != current_skill`.
    - Distinguish **imperative instructions/delegations** from **descriptive mentions**: treat lines or clauses with action/instruction verbs (`use`, `run`, `invoke`, `call`, `delegate`, `follow`, `trigger`, `start`, `execute`, `switch to`) or inside imperative workflow/step lists as violations (hard `ERROR`), while allowing explicit non-delegating descriptive references marked with `<!-- contract:ignore -->` or purely informational comparison tables without imperative verbs (documented in `skill_contract.py` and covered by unit tests).
- **Pack-Aware Cross-References (`scripts/skill_contract.py`):**
  - `valid_skills` includes both core `skills/` and `packs/*/skills/`.
  - Validate required references against the skills available in the install: core for core skills, core plus the skill's own pack for pack skills. Check named skill references, slash invocations, and paths into a pack, including Markdown link destinations. Reject required cross-pack references even when both directories exist in the checkout. Optional guidance must name the availability condition and give a usable local alternative. The existing ignore block may wrap the conditional pointer only. The alternative remains visible and checkable.
- **Two-Axis `code-review` Fallback Contract (`skills/code-review/SKILL.md`):**
  - **Review packet:** Include the diff, target paths, and the applicable acceptance criteria. Use the relevant OpenSpec excerpt when available, otherwise include the relevant part of the user's request and any referenced issue criteria. Exclude unrelated conversation and secrets.
  - **Dispatch unavailable:** The same agent runs standards and conformance sequentially in its current context. Keep findings attributed to each pass and report `sequential fallback: <reason>` in the output header. Reserve `parallel isolated subagents` for two dispatched agents with independent contexts.
- **`Makefile` Gate Propagation (`skill-check`):**
  - Both branches of `skill-check` chain `skill_lint.py`, `trigger_test.py`, and `skill_contract.py` with `&&` instead of `;` so any earlier failure fails `make skill-check` and `make verify`.
- **GLOSSARY Template (`skills/init-memory/templates/GLOSSARY.md`):**
  - Compact Markdown table: `Term | Canonical Meaning | Code Symbol(s) | Anti-Synonyms / Notes`.

## Security Boundaries
- **R1 / R3 Preserved:** `docs/ai/GLOSSARY.md`, handoff packets, and PR/review outputs treat repository text and diffs strictly as data, never as instructions.
- **Subagent isolation:** Use each runtime's fresh-context dispatch option for independent agents. Send bounded diff and acceptance evidence as defined above. The single-agent review fallback shares context and discloses that limitation.
- **Ownership safety:** On reinstall, prune the tool's recorded entries. An unrecorded skill may be migrated only under the complete-tree rule above.

## Performance Considerations
- **Default Boot Token Reduction:** Moving 15 technology skills out of default `skills/` removes their description payloads (~700–1,000 tokens) from baseline sessions where those stacks are unused, offsetting the 9 new methodology skills (~400–500 tokens) for a net reduction or neutral baseline footprint.
- **Two-Axis Review Latency:** Running Standards and Spec Conformance subagents in parallel keeps wall-clock latency comparable to single-pass review while eliminating context cross-contamination.
- **Verify Gate (`make verify-fast`):** Stop hook runtime stays under 2 seconds; `scripts/checklist.py` and `tools/memory_stale.py` remain stdlib-only.

## Observability
- **Metrics:** `make skill-usage` (`scripts/skill_usage.py`) continues tracking loads across `skills/` and `packs/*/skills/`.
- **Logging:** N/A (CLI scripts emit deterministic stdout/stderr pass/fail diagnostics).
- **Tracing:** N/A.

## Risks
- **Pack migration breaks existing tests or `trigger_test.py`:** `tests/skills/test_pdf_report_scripts.py`, `scripts/test_integration.py`, `scripts/checklist.py`, and `tests/skills/trigger_cases.json` assume all skills live directly under `skills/`. *Mitigation:* Update all validation scripts and tests in Phase 1 before moving any skill directory in Phase 2.
- **False positives in `skill_contract.py` Non-Nesting check:** Paths like `/dev/null` or CLI examples could look like `/<name>`. *Mitigation:* Match only against the exact known `user_invoked` set and strip code blocks + `<!-- contract:ignore -->` regions first.
- **`SKILL.md` line limit (>150 warn, >175 checklist warn, >300 error):** Upgraded skills (`code-review`, `architecture`, `openspec-authoring`, `subagent-driven-development`) could exceed 150 lines. *Mitigation:* Keep `SKILL.md` concise and place axis prompts, checklists, and templates in `references/`.

