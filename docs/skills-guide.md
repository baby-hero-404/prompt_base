# Developer Guide: Adding a New Skill

> How to add a skill to Prompt Base, or to your own fork of it.
>
> Working with an agent? Run `/build-skill <topic>`: it researches existing skills and official docs, writes a discovery report in `docs/discovery/`, agrees decisions with you, then scaffolds and verifies the skill. `/create-skill` only scaffolds.

---

## 📋 Prerequisites

- The repository cloned locally
- Python 3.9+
- PyYAML (`pip install pyyaml` in a virtual environment): used by `make registry` and the quality gates

---

## 🧠 How Skills Work

A skill is a folder `skills/<name>/` with a `SKILL.md` ([Agent Skills](https://agentskills.io) format). Skills are flat: there are no category folders.

```
Every session: the tool keeps each skill's name + description in context
     │
     ├── Task matches a description (or the user runs /<name>) → SKILL.md body is read
     ├── SKILL.md points to references/ → only the needed section is read
     └── Sub-task done → the agent stops relying on it
```

The **description is the trigger**. Write it for the moment the skill is needed, not as a summary of its content.

---

## 🚀 Step by Step

### 1. Scaffold

```bash
make new-skill NAME=redis-patterns DESCRIPTION="Use when designing Redis caching, sessions, pub/sub or rate limiting. Triggers on redis, cache-aside, rate limit."
```

This creates `skills/redis-patterns/SKILL.md` from a template (with `reviewed:` set to today), refreshes `registry.min.json` and runs `make install`. Pass `--no-install` to `scripts/create_skill.py` to skip the install.

### 2. Write `SKILL.md`

```markdown
---
name: redis-patterns
description: "Use when designing Redis caching, sessions, pub/sub or rate limiting. Triggers on redis, cache-aside, rate limit."
allowed-tools: Read, Write, Edit, Glob, Grep
reviewed: 2026-12-01
---

# Redis Patterns

> One-line principle.

## When to Use
## Core Principles
## Anti-Patterns
```

| Field | Required | Notes |
|-------|----------|-------|
| `name` | Yes | Same as the folder name, kebab-case |
| `description` | Yes | Must contain "Use when" or "Triggers on" (lint error otherwise). "Triggers on" keywords feed the trigger test |
| `allowed-tools` | No | Tools the agent may use while the skill is active |
| `reviewed` | No | Date the content was last checked against current sources; lint warns after 180 days |
| `eval` | No | `required` makes `skill-check` ask for a golden eval |
| `disable-model-invocation` | No | `true` = runs only when called by name (Claude Code). Add `agents/openai.yaml` with `policy: allow_implicit_invocation: false` for Codex, and say "Only on explicit request" in the description for Antigravity |

> ❌ `"Redis database skill"`: no trigger, matches everything or nothing.
> ✅ `"Use when designing Redis caching, sessions, pub/sub or rate limiting. Triggers on redis, cache-aside, rate limit."`

### 3. Add supporting files (optional)

```
redis-patterns/
├── SKILL.md          # required; body ≤ 150 lines (lint warns), ≤ 300 (lint error)
├── references/       # detail loaded on demand, one topic per file
├── scripts/          # helper scripts the skill tells the agent to run
├── templates/        # code or config templates
└── agents/openai.yaml  # Codex invocation policy (run-by-name skills)
```

Point to them from `SKILL.md` with a table that says when to read each file. Paths in backticks are checked by the contract gate, so they must exist.

### 4. Add trigger cases

Add prompts that should (and should not) select the skill to `tests/skills/trigger_cases.json`. A skill with none only gets a warning, but the cases are what keep its description honest.

### 5. Validate

```bash
make skill-check SKILL=redis-patterns   # Tier 1 lint, Tier 2 trigger test, Tier 0 contract
make registry                           # refresh registry.min.json (used by the gates and usage report)
make verify                             # full gate: audit, tests, skill gates, memory freshness
```

### 6. Golden eval (optional)

With `eval: required`, add golden tasks under `evals/golden/<name>/` and run:

```bash
make skill-eval SKILL=redis-patterns
```

It compares `HEAD` against your change on the golden tasks with an LLM judge. It needs `GEMINI_API_KEY` in the environment or in `.env` at the repo root; set `GEMINI_MODEL` to change the default model.

### 7. Install and journal

`make install` copies the skill to every tool. Record significant eval outcomes or rollbacks in `docs/reports/skill-feedback.md`.

### 8. Keep it used and current

- Update `reviewed:` whenever you re-check the content against current sources.
- `make skill-usage [DAYS=90]` writes `docs/reports/skill-usage-<date>.md` (local, gitignored): loads per agent (including `/name` runs), token cost, review age, who references the skill, and a recommendation.
- Unused for the whole window and referenced by nothing: `make skill-archive SKILL=<name>`. Its trigger cases and golden evals move with it, and the next `make install` removes it from every tool.
- Needed again: `make skill-restore SKILL=<name>`, then `/build-skill` to refresh it: an archived skill was not maintained.

---

## 📐 Writing Guidelines

| Do | Why |
|----|-----|
| Tables and decision trees | Fast to scan, few tokens |
| Concrete code examples | Patterns the agent can follow |
| Anti-patterns ("NEVER do") | Prevents the common mistakes |
| Move detail to `references/` | Keeps the always-read body short |

| Avoid | Why |
|-------|-----|
| Long prose | Costs context in every session that loads the skill |
| Content duplicated from another skill | Two owners drift apart; link instead |
| Broad descriptions | False matches load the skill when it is not needed |
| Personal or project-specific rules | They belong in `~/.agents/personal.md` or the project's own rules |

---

## 🔧 Useful Commands

| Command | Purpose |
|---------|---------|
| `make new-skill NAME=… DESCRIPTION=…` | Scaffold a skill |
| `make skill-check [SKILL=…]` | Lint, trigger test, contract |
| `make registry` | Rebuild `registry.min.json` from every `SKILL.md` |
| `make audit` | Structure check |
| `make test` | All unit and integration tests |
| `make verify` | Full gate |
| `make skill-usage` | Usage and freshness report |
| `make install` | Install rules and skills for all tools |

---

## ❓ FAQ

### My skill isn't being triggered: what's wrong?

The description does not match how people ask for it. Rewrite it around the situation ("Use when …") and the words users say ("Triggers on …"), then add trigger cases.

### Do I need to edit `AGENTS.md` when adding a skill?

No. Tools discover skills from their descriptions. Edit `AGENTS.md` only to change rules that apply to every project.

### Can a skill have sub-files?

Yes. Use a content map table in `SKILL.md`; see `skills/app-builder/` for a multi-file skill.
