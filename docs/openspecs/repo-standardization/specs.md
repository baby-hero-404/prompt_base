# Expected Behavior: Standardize the repo on Agent Skills

## Scenario: Converted workflow runs only when asked
**When:**
- The user types `/brainstorm` (or any of the 11 converted names) in Claude Code, Antigravity or Codex (`$brainstorm`).

**Then:**
- The skill's procedure runs with the arguments, same steps as the old workflow.
- Claude Code never invokes it on its own (`disable-model-invocation: true`) and its description is not in context.
- Codex does not invoke it implicitly (`agents/openai.yaml`: `allow_implicit_invocation: false`).
- Antigravity may list it; its description states it runs only when the user invokes `/<name>`.

## Scenario: Archived workflow is gone cleanly
**When:**
- After `make install`, the user types `/review`.

**Then:**
- No stale copy answers it (no file under `~/.claude/commands`, `~/.claude/global_workflows`, `~/.gemini/config/global_workflows`).
- Rules and docs point to the replacement (`/code-review`).

## Scenario: Rules come from one file
**When:**
- `AGENTS.md` changes and `make install` runs.

**Then:**
- `~/.claude/CLAUDE.md`, `~/.gemini/GEMINI.md` and `~/.codex/AGENTS.md` carry the same Rules text, each with its own title and a Layout table listing only that tool's paths.
- The repo has `AGENTS.md` and a `CLAUDE.md` containing `@AGENTS.md`, and no `GEMINI.md`.

## Scenario: Install keeps what the user created
**When:**
- `~/.claude/skills/my-own-skill/`, `~/.claude/agents/my-agent.md` and user text in `~/.claude/CLAUDE.md` exist, and `make install` runs (first time or again).

**Then:**
- All three are unchanged; only paths listed in `~/.agents/prompt_base/installed.json` (or, on the first run, names this repo ships or archived) are replaced or removed.
- Rules are written between `<!-- prompt-base:start -->` and `<!-- prompt-base:end -->`; text outside the block is kept.

## Scenario: Personal layer is optional and local
**When:**
- `~/.agents/personal.md` exists and `make install` runs.

**Then:**
- Its content appears in each rendered rules block under a "Personal preferences" heading; the repo is unchanged.
- Without the file, the block has no personal section and install succeeds.

## Failure Scenario: Rules block markers are broken
**When:**
- The user's rules file has a start marker without an end marker (or the reverse).

**Then:**
- Install stops for that tool with the file path named and writes nothing to it.

## Scenario: Codex reads skills from the documented path
**When:**
- `make install-codex` runs.

**Then:**
- Skills are in `~/.agents/skills/<name>/SKILL.md`; `~/.codex/skills` from a previous install is removed (no duplicate listings); rules are in `~/.codex/AGENTS.md`.

## Scenario: Usage report counts slash runs of skills
**When:**
- A Claude transcript has `<command-name>/brainstorm</command-name>` and `brainstorm` is a skill.

**Then:**
- `skill_usage.py` counts it as a use of the skill (not a workflow), and the report has no Workflows section.

## Scenario: Archiving a skill moves its golden eval
**When:**
- `make skill-archive SKILL=x` and `evals/golden/x/` exists.

**Then:**
- The eval moves with the skill (`archive/skills/x/evals/`) and `restore` moves it back.

## Failure Scenario: Rules source missing a marker
**When:**
- `render_rules.py` runs and `AGENTS.md` lacks the Layout block markers.

**Then:**
- It exits non-zero with the missing marker named, and the install stops before writing any rules file.

## Failure Scenario: Unknown install target
**When:**
- `render_rules.py` is asked for a target other than claude, gemini, codex.

**Then:**
- It exits non-zero listing the valid targets; nothing is written.

## Failure Scenario: Agent archive while still named
**When:**
- `make agent-archive AGENT=backend-specialist` runs before `app-builder` stops naming it.

**Then:**
- It refuses (existing behavior), so Phase 3 edits references first.

## Invariants
- Every skill in `skills/` passes `make skill-check`; every slash command the rules or docs mention exists as a skill.
- No installed file references `global_workflows` or an archived agent, or tells the agent to read `registry.min.json` (framework-maintenance skills may run `make registry`).
- `make verify` runs all test suites (`scripts/test_*.py`, `tests/**`, `tools/tests/`) and passes after every phase.
- Nothing is deleted or overwritten in the user's home directory except paths this installer owns (ownership record, or names this repo ships or archived on the first run).
- The repo contains no data about a particular user; shipped skills and rules are in English.

## Rules
- Converted skills keep their name, so muscle memory and the usage history (matched by name) carry over.
- Descriptions of converted skills follow lint: start with "Use when the user runs /<name> …".
- The repo `AGENTS.md` Layout table is tool-neutral (one column per tool); rendered copies keep only their tool's column.

## Constraints
- Standard library only for new scripts (installer convention).
- Frontmatter additions are limited to `disable-model-invocation`; Codex policy lives in `agents/openai.yaml` so `SKILL.md` stays close to the six-field spec.
