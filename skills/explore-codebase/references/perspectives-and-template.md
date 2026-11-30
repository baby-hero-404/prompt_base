# Analysis Perspectives, Dissection Checklist & Report Template

Detail moved out of `SKILL.md`. Load it for **full report mode**, or when writing any section below in depth.

## The 9 Analysis Perspectives

Cover all of these in full-report mode — each grounded in concrete files:

1. **Architecture** — *scope: system structure only — layers, folder structure, dependency direction* — and *why it was chosen*. Explicitly identify **"The Glue"**: how dependency injection, event buses, middleware, or plugin registries wire the isolated modules together — juniors understand components but miss the wiring. Reconstruct the **implicit ADRs** (Decision / Evidence / Benefits / Trade-offs) and, when git history helps, the **architecture evolution**: original approach → significant refactors → current approach, with likely reasons.
2. **Patterns & Engineering Gems** — reusable design patterns (why they fit, pros/cons), elegant or uncommon techniques dissected per the checklist below (problem → why common implementations are weaker → why this one is elegant → trade-offs → reusable lesson), and specific files containing particularly valuable code, with file refs and supporting files.
3. **Code Quality** — coding style, naming, readability, maintainability.
4. **Engineering Practices** — *scope: the delivery machinery* — testing, CI/CD, logging, observability, configuration, error handling, validation, security, deployment.
5. **What You Can Learn** — top 10 concepts ranked, each with: concept, file path, why useful, difficulty (⭐–⭐⭐⭐⭐⭐), suggested learning order.
6. **Reading Guide** — a level-based path, not a calendar: **L0** Build & Run → **L1** Entry Points → **L2** Core Abstractions → **L3** Architecture Glue → **L4** Engineering Gems → **L5** Reimplement a Key Component.
7. **Anti-Patterns & What NOT to Copy** — flaws framed as lessons, *plus* sound decisions that are context-bound (legacy constraints, unusual scale, compatibility) — state when each should **not** be adopted elsewhere.
8. **Overall Evaluation** — score /10 on Architecture, Maintainability, Scalability, Clean Code, Learning Value — plus **Questions Worth Asking** (open architectural questions the code raises, e.g. *why Redis instead of PostgreSQL? why events instead of polling?*) and a final **Learning Roadmap**.
9. **Applied Takeaways** — the transfer step. For each promising idea: *(a)* what the mechanism is, *(b)* **how to apply it to the user's current project**, named explicitly and mapped to its real stack (e.g. "add an `agent_procedural_memory` table in the existing PostgreSQL schema; combine full-text search with `pgvector` via RRF"), *(c)* **impact, implementation effort, risk, and estimated dev time** — then **rank the list by adoption priority** so the user knows what to adopt first. If the current/destination project is unknown, **ask the user which project the learnings should be applied to** before writing this section.

## Dissection Checklist (Phase 2, the senior lens)

Whenever you find a piece of code that is particularly elegant, **stop and explain**:
- What problem it solves, and why it is elegant.
- What alternatives exist, why the common implementations are weaker, and what would happen if another approach was chosen.
- What trade-offs the author accepted.
- Which engineering principles it demonstrates — the **reusable lesson** to carry to other projects.
- What senior engineers usually notice here — and what juniors often miss.
- Which files deserve repeated reading.

**Architecture evolution (git):** when an implementation looks strange or unusually clever — or the architecture clearly shifted at some point — use `git log --follow <file>` / `git blame` to reconstruct: original approach → significant refactors → current approach, and the likely reasons. The *why* behind a trade-off is often buried in commit messages rather than the code itself.

## Report Template (full report mode)

For large projects, expand "Top 10" to "Top 20 Things Worth Learning".

```markdown
# Project Discovery Report — <name>

## TL;DR
<Plain, non-technical language. What problem does this project solve, and how, in 2-3 sentences? No jargon, no acronyms, no file paths — a newcomer should understand this before reading anything else.>

## Technical Overview
- **Stack:** <languages, frameworks, key infra>
- **Scale/Maturity:** <size, age, production status>

## Best Features
<3–5 standout capabilities with design analysis and any measured results; file refs>

## Applied Takeaways — for <current project> (ranked by adoption priority)
1. **<Idea>** — What: <mechanism, file ref>. Apply: <concrete change in the current project's real stack — table/module/library>. Impact: <H/M/L> · Effort: <H/M/L> · Risk: <H/M/L> · Est. time: <...>

## Architecture
<style, layers, dependency direction, WHY it was chosen; mermaid diagram; evolution per git history: original → refactors → current, with likely reasons; confidence label on major claims>

### Inferred ADRs
| Decision | Evidence | Benefits | Trade-offs | Confidence |
|---|---|---|---|---|

## Main Flow
<end-to-end runtime flow of the core scenario as a mermaid flowchart, from entry point to output>

## Patterns & Engineering Gems
<reusable patterns with file refs and pros/cons; elegant implementations dissected per the checklist (problem → why common is weaker → why this is elegant → trade-offs → reusable lesson); code quality verdict>

## Engineering Practices
<testing, CI/CD, logging, config, error handling, validation, security, deployment findings>

## Top 10 Things Worth Learning
| # | Concept | File | Why Useful | Difficulty | Order |
|---|---------|------|-----------|------------|-------|

## Reading Guide (by level)
**L0 Build & Run:** ... **L1 Entry Points:** ... **L2 Core Abstractions:** ... **L3 Architecture Glue:** ... **L4 Engineering Gems:** ... **L5 Reimplement a Key Component:** ...

## Anti-Patterns & What NOT to Copy
<flaws framed as lessons; context-bound decisions (legacy/scale/compatibility) and when NOT to adopt them>

## Questions Worth Asking
<open architectural questions the code raises, to push understanding deeper>

## Overall Evaluation
| Architecture | Maintainability | Scalability | Clean Code | Learning Value |
|---|---|---|---|---|
| x/10 | x/10 | x/10 | x/10 | x/10 |

## Learning Roadmap
<week-by-week path from reading to reimplementing the core ideas>
```
