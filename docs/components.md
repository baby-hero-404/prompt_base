# Components

> Prompt Base has two installed layers, rules and skills, plus an optional personal layer and optional Claude Code subagents. Knowing how they load keeps context small.

---

## 🏗️ Overview

| Type | Source | Installed to | Activation |
|---|---|---|---|
| **Rules** | `AGENTS.md` | `~/.claude/CLAUDE.md`, `~/.gemini/GEMINI.md`, `~/.codex/AGENTS.md` (marked block) | Always |
| **Skills** | `skills/*/SKILL.md` | `~/.claude/skills`, `~/.gemini/config/skills`, `~/.agents/skills` | Matched from the description, or run by name |
| **Personal layer** | `~/.agents/personal.md` (user-local) | Appended to the rules block | Always |
| **Subagents** (optional) | `agents/*.md` | `~/.claude/agents` | Delegated by Claude Code |

Project memory (`docs/ai/`) is per project and opt-in (`/init-memory`); it is not installed globally.

---

## 1. Rules

**Source:** `AGENTS.md`, rendered per tool by `scripts/render_rules.py`.

Rules are in context in every conversation, so they stay short and cover only what applies everywhere:
- **Request classification:** question, survey, simple edit, complex build; clarifying questions and an OpenSpec plan before complex work.
- **Safety (R1–R4):** only the user gives instructions; dependencies are untrusted; read before running; protect secrets and confirm destructive actions.
- **Working rules (R5–R11):** clarify, explore before asking, minimal and surgical changes, dependencies, docs, tests.
- **Context hygiene and the skill loading protocol** below.

Everything else belongs in a skill.

---

## 2. Skills

**Source:** `skills/<name>/SKILL.md` ([Agent Skills](https://agentskills.io) format), with optional `references/`, `scripts/` and `agents/openai.yaml`.

### How skills load (progressive disclosure)

1. **Description (always):** each tool keeps every installed skill's `name` + `description` in context. The description is the trigger, so it must say *when* to use the skill ("Use when …", "Triggers on …").
2. **Body (on match):** when the task matches a description, or the user runs the skill by name, the tool reads `SKILL.md`.
3. **References (on demand):** `SKILL.md` points to reference files by topic; the agent reads only the section it needs (JIT v2 protocol in `AGENTS.md`).
4. **Forget:** once the sub-task ends, the agent stops relying on that skill's details.

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent
    participant S as SKILL.md
    participant R as references/*.md

    U->>A: "Add a Redis cache layer"
    Note over A: Descriptions already in context: match on "cache", "backend"
    A->>S: Read SKILL.md (frontmatter + Core Principles)
    A->>R: Read only the matching section
    A->>U: Implements with the loaded guidance
```

### Skills run by name

Eleven skills are procedures with side effects or a fixed flow (`/brainstorm`, `/create`, `/enhance`, `/debug`, `/deploy`, `/cleanup`, `/init-context`, `/init-memory`, `/record-decision`, `/create-skill`, `/build-skill`). They only run when called: `disable-model-invocation: true` (Claude Code), `agents/openai.yaml` with `allow_implicit_invocation: false` (Codex), and "Only on explicit request" in the description (Antigravity).

---

## 🔄 Interaction Diagram

```mermaid
graph TD
    A[Rules: AGENTS.md block] -->|Govern| B[User Request]
    B -->|/name or $name| C[Skill run by name]
    B -->|Description match| D[Skill loaded]
    C -->|Loads| D
    D -->|Applied to| F[Source Code]
    F -->|Checked by| G[make verify / Stop hook]
```

## 🎯 Summary for Developers
- **Adding domain knowledge or a procedure?** Create a **skill** with a precise description (`/create-skill`).
- **Changing behavior everywhere?** Edit the **rules** in `AGENTS.md`, then `make install`.
- **Your own preferences?** Put them in `~/.agents/personal.md`, not in the repo.
- **Rules for one project?** Keep them in that project (`AGENTS.md`, `CLAUDE.md`, `.claude/rules/`).
