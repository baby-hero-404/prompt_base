# Expected Behavior: Merge mattpocock/skills Methodology, Selected Skills, and Domain Packs

## Scenario: Non-trivial request triggers Grilling Protocol before mutation
**When:**
- A user submits a complex build, design, or refactoring request (or invokes `/grill-me` or `/grill-with-docs`).

**Then:**
- The agent invokes the `grilling` protocol before modifying code or writing implementation specs: systematically resolving branches of the decision tree, probing failure modes, security/data boundaries, and edge cases.
- When `/grill-with-docs` is used (or `docs/ai/` exists in the project), the agent also checks terminology against `docs/ai/GLOSSARY.md` and `docs/ai/DOMAIN.md`, proposing updates to `GLOSSARY.md` and ADRs before implementation.

## Failure Scenario: Agent skips alignment on ambiguous high-complexity request
**When:**
- A request has unresolved architectural branches, missing failure-path behavior, or undefined domain terms, and the agent attempts to emit code after trivial or zero questions.

**Then:**
- Rule R5 (`AGENTS.md`) and `grilling` block code mutation until the open branches are resolved with the user and captured in `docs/openspecs/<task>/`.

## Scenario: Ubiquitous Language bootstrap and recovery via `docs/ai/GLOSSARY.md`
**When:**
- A user runs `/init-memory` in a repository (Creation or Refresh mode), or runs `/wait-what` on a confusing agent response, or triggers `domain-modeling`.

**Then:**
- `/init-memory` creates or updates `docs/ai/GLOSSARY.md` from `skills/init-memory/templates/GLOSSARY.md`, mapping canonical terms, code symbols, and anti-synonyms.
- `domain-modeling` challenges newly proposed entity/event names against `docs/ai/GLOSSARY.md` to prevent synonymous drift.
- `/wait-what` re-explains the previous response in plain language anchored to `docs/ai/GLOSSARY.md` terms.

## Failure Scenario: `/init-memory` runs in a project missing `docs/ai/GLOSSARY.md` during Refresh mode
**When:**
- `docs/ai/` already exists (`PROFILE.md`, `DOMAIN.md`, `manifest.json`), but `docs/ai/GLOSSARY.md` is absent.

**Then:**
- `/init-memory` preserves existing `PROFILE.md`, `DOMAIN.md`, and `manifest.json` in place, offers to add `docs/ai/GLOSSARY.md` from template, and updates `manifest.json` checksums only after user confirmation.

## Scenario: Two-Axis Parallel `code-review` with `fork_context=false`
**When:**
- `code-review` is run on a completed change set before commit or completion.

**Then:**
- When isolated dispatch is available, the orchestrator launches two independent subagents with a bounded packet containing the diff, target paths, and the applicable acceptance criteria (OpenSpec excerpt or relevant user request and issue criteria).
  - **Axis A (Standards & Smells):** checks diff scope, reuse, leftovers, simplicity, orphans, tests, secrets, and Martin Fowler smells.
  - **Axis B (Conformance):** compares the diff against the supplied criteria for missing requirements or unrequested scope.
- The parent consolidates both outputs into a single prioritized audit report.

## Failure Scenario: Two-Axis `code-review` detects unverified diff or spec drift
**When:**
- Axis A finds unrequested edits/secrets/leftovers or Axis B finds missing spec scenarios or unimplemented acceptance criteria.

**Then:**
- The consolidated review blocks completion reporting, reports exact `file:line` evidence (or missing spec scenario), and requires remediation and re-verification before claiming done.

## Scenario: Two-Axis `code-review` on a small fix without an OpenSpec
**When:**
- `code-review` runs on a change set that has no corresponding `docs/openspecs/<task>/` directory.

**Then:**
- Axis A runs Standards, Smells & Diff Scope normally.
- Axis B (Conformance) evaluates the diff directly against the user's explicit request / prompt and any referenced issue acceptance criteria rather than failing for a missing OpenSpec directory.

## Scenario: `code-review` when isolated subagent dispatch is unavailable
**When:**
- The active session lacks permission, tool support, or capacity to launch `fork_context=false` subagents.

**Then:**
- One agent runs Axis A and Axis B sequentially in its current conversation context, records findings separately for each pass, and uses the same acceptance criteria it would have sent to Axis B.
- The review report explicitly discloses the execution mode (`sequential fallback: <reason>`) instead of claiming parallel subagent execution.

## Scenario: Tracer-bullet task decomposition and parallel worktree execution
**When:**
- An engineer authors a Medium or Large OpenSpec (`openspec-authoring`) and executes it via `subagent-driven-development`.

**Then:**
- `tasks.md` decomposes work into small vertical tracer-bullet chunks, each declaring `Depends on:` edges and concrete `Verify:` seams.
- `subagent-driven-development` dispatches independent frontier chunks concurrently using `fork_context=false` task packets (and optional isolated git worktrees), enforcing TDD (`tdd-workflow`) and verification per chunk.

## Scenario: Non-Nesting Invariant passes on compliant skills
**When:**
- User-invoked skills (`disable-model-invocation: true`, e.g. `/grill-me`, `/grill-with-docs`, `/enhance`, `/build-skill`) delegate only to model-invoked skills (`grilling`, `domain-modeling`, `code-cleanup`, `code-review`, etc.) or scripts.

**Then:**
- `python3 scripts/skill_contract.py` (and `make skill-check`) exits `0` with no non-nesting errors.

## Failure Scenario: Skill nests a user-invoked skill (including inline backticks)
**When:**
- Any `SKILL.md` (user-invoked or model-invoked) outside fenced code blocks and `<!-- contract:ignore -->` blocks instructs or delegates to another skill that has `disable-model-invocation: true` (via `<name> skill`, `/<name>`, or inline-backticked `` `/<name>` `` such as ``Use `/build-skill` instead``).

**Then:**
- `python3 scripts/skill_contract.py` reports a contract `ERROR` naming the offending source skill and nested target skill and exits `1`.
- Purely descriptive mentions (without imperative delegation verbs or wrapped in `<!-- contract:ignore -->`) do not trigger a false positive.

## Scenario: First-run migration preserves unrecorded user-owned same-name skill
**When:**
- A tool home has no `~/.agents/prompt_base/installed.json` record and no legacy Prompt Base footprint, and already contains a user-authored skill matching a pack or core skill name (for example `~/.claude/skills/python-best-practices/SKILL.md`).
- The user runs a core-only `make install` (or `make install PACKS=backend`).

**Then:**
- The unrecorded directory stays intact and out of the ownership record. The installer reports a skipped destination if the selected pack would write there.

## Scenario: Migration in a home with genuine legacy files
**When:**
- A tool with no ownership entry has a legacy Prompt Base footprint. A same-name skill is user-authored, or it has the shipped `SKILL.md` plus an extra or edited helper file.

**Then:**
- On core-only and selected-pack installs, preserve every entry and its contents, report the skipped skill path, and leave it unowned. A subsequent reinstall also preserves it. In a separate positive case, a complete known legacy tree may be replaced and recorded if selected, or removed if deselected.

## Scenario: Each domain pack works with core alone

| Install selection | Expected behavior |
|---|---|
| `PACKS=mobile` | The final UI audit in `mobile-design` can be completed using the installed guidance. |
| `PACKS=web` | The navigation and responsive-layout steps in `ux-ui-pro-max` can be completed using the installed guidance. |
| `PACKS=mobile,web` | Optional pointers between the skills resolve to installed files. |

A required reference to another optional pack fails the contract check even when the target exists in the checkout.

## Scenario: Golden evaluation follows a moved skill

**When** `pdf-report-writing` moves into the specialty pack and the developer has installed only core:

- `make skill-eval SKILL=pdf-report-writing` resolves the pack directory in the checkout and looks up golden tasks by the existing skill ID.
- `make eval-coverage` counts the skill once, under covered or missing according to its golden task files.
- A comparison to a pre-move revision reads the baseline from its former core path. If the skill is absent at that revision, the evaluator reports `UNVERIFIED`.

## Scenario: Default core install, selective domain pack install, and `/create-skill` reinstall preservation
**When:**
- A user runs `make install` with no prior record and no `PACKS` argument, or runs `make install PACKS=web`, and later runs `/create-skill` (`scripts/create_skill.py`, which invokes bare `make install` without `PACKS`).

**Then:**
- On initial install with no `PACKS`, `scripts/install.py` installs only `skills/` (core methodology/governance/meta-skills) and records `"packs": []` alongside written paths in `~/.agents/prompt_base/installed.json`.
- With `PACKS=web`, `scripts/install.py` installs `skills/` plus `packs/pack-web/skills/` and records `"packs": ["web"]`.
- When `scripts/create_skill.py` subsequently runs bare `make install`, `scripts/install.py` preserves `"packs": ["web"]`, keeping `pack-web` skills installed alongside the newly scaffolded skill.

## Scenario: `/create` remains functional on a core-only install
**When:**
- A user runs `make install` with no packs (`"packs": []`) and invokes `/create`.

**Then:**
- `/create` and `app-builder` are both installed in core `skills/`, pass `scripts/skill_contract.py` with zero dangling references, and guide scaffolding using built-in templates (treating `packs/` skills as optional enhancements when installed).

## Scenario: Explicitly changing or clearing packs on reinstall
**When:**
- A user previously ran `make install PACKS=web,backend` and later runs `make install PACKS=web` or `make install PACKS=none`.

**Then:**
- `scripts/install.py` updates `"packs"` in `~/.agents/prompt_base/installed.json` and removes only the unselected pack skills (`pack-backend`, or all packs for `PACKS=none`) recorded in `installed.json`, preserving all core skills and all user-owned unrecorded skills.

## Scenario: Documented script paths work in checkout and after pack install
**When:**
- A user runs a documented command from a moved pack skill in the repo checkout (for example `python3 packs/pack-specialty/skills/pdf-report-writing/scripts/generate_pdf.py --help`) or installs that pack (`make install PACKS=specialty`) and reads the installed `SKILL.md`.

**Then:**
- The checkout command executes directly against `packs/pack-specialty/skills/...`.
- During install, `scripts/render_rules.py` `rewrite_paths()` rewrites `packs/pack-specialty/skills/` to the tool's installed skills directory (`~/.claude/skills/`, `~/.gemini/config/skills/`, or `~/.agents/skills/`), and the rewritten installed command resolves inside that installed folder.

## Failure Scenario: `make skill-check` fails when lint or trigger evaluation fails
**When:**
- `scripts/skill_lint.py` or `scripts/trigger_test.py` exits non-zero (for example due to a failing trigger fixture) even though `scripts/skill_contract.py` would pass.

**Then:**
- `make skill-check` (and therefore `make verify`) aborts immediately via `&&` chaining and exits non-zero.

## Failure Scenario: Unknown pack name passed to installer
**When:**
- `scripts/install.py <tool> --packs nonexistent` is executed.

**Then:**
- `scripts/install.py` exits non-zero (exit code `2`) before modifying any files or `installed.json`, listing valid pack names.

## Failure Scenario: Core skill depends directly on an uninstalled pack skill
**When:**
- A skill under `skills/` references a skill living in `packs/` as a mandatory dependency outside `<!-- contract:ignore -->`.

**Then:**
- `scripts/skill_contract.py` fails with an `ERROR` so core installs remain self-contained when zero packs are selected.

## Scenario: Session recovery, retro, PR synthesis, and agent authoring skills
**When:**
- The user runs `/handoff`, `/retro`, or triggers `pr` or `writing-for-agents`.

**Then:**
- `/handoff` emits a dense, structured resume packet (goal, verified state, open decisions, next tracer-bullet chunk, exact file paths).
- `/retro` audits the session for environment friction, stale steering docs, weak tests, or tooling gaps, ranked by severity.
- `pr` structures PR descriptions with clarifying visual, before/after verification evidence, blast radius, and one-way versus two-way door risk.
- `writing-for-agents` guides creation/refactoring of `AGENTS.md`, `SKILL.md`, and pointers using progressive disclosure and full technical words (no BPE-splitting abbreviations).

## Invariants
- **Single rules source:** `AGENTS.md` remains the sole global rules source; `CLAUDE.md` contains `@AGENTS.md`; no `GEMINI.md` exists in the repo.
- **Non-Nesting Invariant:** No skill (user-invoked or model-invoked) may invoke or delegate to a `disable-model-invocation: true` skill.
- **Context Isolation (`fork_context=false`):** Subagents launched by `code-review` or `subagent-driven-development` receive clean, task-scoped packets and never inherit full parent conversation history.
- **Ownership-safe install:** Reinstalls prune only the tool's recorded entries. On first migration, replacing or removing an unrecorded skill requires both a legacy footprint and a complete known tree match. Customized or unverifiable skill directories are preserved. Rules-file ownership continues to use the existing marker and legacy migration contract.
- **Run-by-name parity:** Every skill with `disable-model-invocation: true` ships a matching `agents/openai.yaml` with `allow_implicit_invocation: false`.

## Rules
- All new and modified `SKILL.md` files must pass `scripts/skill_lint.py` (valid frontmatter, description containing `Use when` or `Triggers on`, `reviewed: YYYY-MM-DD`, body <= 300 lines and target <= 150 lines), `scripts/skill_contract.py`, and `scripts/trigger_test.py`.
- Moving a skill to `packs/` must keep its existing `tests/skills/` unit tests and `trigger_cases.json` coverage green under `make test` and `make skill-check`.
- Every `docs/ai/` template change or `ARCHITECTURE.md` / `README.md` / `Makefile` / `AGENTS.md` / `scripts/install.py` / `registry.min.json` edit must end with `python3 tools/memory_stale.py --root . --update` after reviewing `docs/ai/` freshness.

## Constraints
- Core `skills/` and `scripts/` must remain Python standard library only (plus `pyyaml` where `skill_lint.py` / `generate_registry.py` already use it); `scripts/install.py` and `scripts/render_rules.py` must remain Python stdlib only.
- Do not run `make install` automatically without informing the user of side effects outside the workspace (R3).

