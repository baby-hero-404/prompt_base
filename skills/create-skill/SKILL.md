---
name: create-skill
description: "Use when the user runs /create-skill to scaffold a new skill (folder, SKILL.md, frontmatter, registry sync) without manual boilerplate. Only on explicit request."
disable-model-invocation: true
---

# /create-skill - Skill Scaffolder

$ARGUMENTS

---

## Task
Create a new skill from a name (and optional description) with zero manual boilerplate: folder, `SKILL.md` with valid frontmatter, a duplicate-safety check against both the live registry and the filesystem, then an automatic `make registry` + `make install`.

### Steps

1. **Parse arguments**
   - First token in `$ARGUMENTS` = skill name (required). Skills live flat at `skills/<name>/`; there are no category folders.
   - Look for `--description "..."` (must contain "Use when" or "Triggers on"). If omitted, ask the user for a one-line trigger description before scaffolding — every tool decides when to load the skill from this description, so don't ship a `TODO` description.
   - Look for `--trigger-case "..."`: a prompt that should load the skill (added to `tests/skills/trigger_cases.json`). If omitted, ask for one; the script otherwise stops to prompt for it.
   - Content not decided yet, or the skill needs research first? Stop and ask the user to run `/build-skill` directly instead of scaffolding a placeholder template.

2. **Run the scaffolder**
   ```bash
   python3 scripts/create_skill.py "<name>" --description "<description>" --trigger-case "<prompt>"
   ```
   This script owns the full sequence — duplicate check, directory creation, `SKILL.md` templating, `make registry`, `make install`. Do not hand-roll any of these steps yourself, and do not manually `mkdir`/`Write` a `SKILL.md` in parallel with it.

3. **If the script exits non-zero** (name collision, unknown argument, `make install` failure): report the exact error to the user and stop. Do not silently pick a different name to work around a collision — that's the user's call.

4. **Flesh out the content**
   - The generated `SKILL.md` has `TODO` placeholders under "When to Use," "Core Principles," and "Anti-Patterns." Fill these in with real content — from the conversation context if `/create-skill` was invoked right after discussing a specific gap, or by asking the user.
   - If you change the `description` frontmatter after the initial scaffold, re-run `python3 scripts/generate_registry.py` — the scaffolder only synced the registry once, at creation time.

5. **Confirm**
   - Report the final path and confirm `make registry` lists the skill.
   - It's live after the scaffolder's `make install`, which copies skills to every tool (`~/.claude/skills/`, `~/.gemini/config/skills/`, `~/.agents/skills/`); no separate activation step is needed.

## Usage Examples

- `/create-skill rust-patterns --description "Use when writing or refactoring Rust code, ownership/borrowing, or Cargo workspace setup. Triggers on rust, cargo." --trigger-case "fix this rust borrow checker error"`
- `/create-skill incident-postmortems` (you'll be asked for a description and a trigger case before scaffolding)
