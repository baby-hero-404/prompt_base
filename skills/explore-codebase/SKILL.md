---
name: explore-codebase
description: "Use to reverse-engineer and learn patterns from an unfamiliar codebase. Triggers on: explore codebase, discover project, learn from codebase, reading guide."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
reviewed: 2026-12-04
---

# Project Discovery & Learning

> "Don't just understand what the code does — discover why it was designed that way, what trade-offs were made, and what a senior engineer would notice."

## When to Use
- The user provides a repository/path and wants to **learn from it**, not modify it.
- Requests like "what can I learn from this project", "analyze this repo for learning", "give me a reading guide", "discover this project".
- **Primary use case:** Explore an external codebase to discover architectures, patterns, and implementation techniques that can be **adapted and applied to the user's current project**, with concrete recommendations rather than generic observations.
- Onboarding onto an unfamiliar codebase where design decisions matter more than a feature summary.

## 1. Core Principles

| Principle | Why |
|-----------|-----|
| **Analyze like a Senior Architect** | The output is design decisions, trade-offs, and principles — never a plain feature summary. |
| **Evidence over impression** | Every claim cites a real `file:line` path or authoritative primary documentation verified via Read/Grep. Never invent paths or APIs. |
| **Primary-source dossier** | When investigating external tools or frameworks, verify behavior against official docs/source first and compile cited findings rather than guessing from memory. |
| **Calibrated confidence** | Label major findings **High / Medium / Low** confidence based on evidence strength; never overstate what a partial read supports. |
| **Depth on the elegant 10%** | Skim broadly, then stop and dissect the few genuinely clever implementations in detail. |
| **Learning-oriented output** | Everything converges into ranked concepts, a reading order, and a roadmap the user can follow. |
| **Transfer-oriented output** | The most valuable deliverable is the **Applied Takeaways** section: each idea mapped onto the user's current project with a concrete implementation sketch (which table, which module, which library) — not generic advice. |
| **Read-only mission** | Discovery never modifies the target project. The only artifact written is the report. |
| **Progressive disclosure** | Always explain a concept in plain, non-technical language first — what it is and why it matters — before naming files, functions, or implementation details. A reader unfamiliar with the project must be able to follow the report's opening before hitting any jargon. |

## 2. The 9 Analysis Perspectives

Full-report mode covers all nine, each grounded in concrete files (scope and required content of each: `references/perspectives-and-template.md`):

1. **Architecture**: structure, why it was chosen, "The Glue" that wires modules, inferred ADRs, evolution from git history.
2. **Patterns & Engineering Gems**: reusable patterns and the few elegant implementations, dissected.
3. **Code Quality**: style, naming, readability, maintainability.
4. **Engineering Practices**: testing, CI/CD, logging, config, errors, validation, security, deployment.
5. **What You Can Learn**: top 10 concepts ranked with file, value, difficulty, order.
6. **Reading Guide**: levels L0 Build & Run → L5 Reimplement a Key Component.
7. **Anti-Patterns & What NOT to Copy**: flaws as lessons; context-bound decisions and when not to adopt them.
8. **Overall Evaluation**: scores /10, Questions Worth Asking, Learning Roadmap.
9. **Applied Takeaways**: each idea mapped onto the user's current project (real tables, modules, libraries), with impact, effort, risk, time, ranked by adoption priority. Unknown destination project: ask first.

## 3. Workflow (Survey → Dissect → Teach)

### Phase 1: Survey (graph-first, not linear)
- Map the repo: `Glob` the tree, read manifests (`package.json`, `pyproject.toml`, `go.mod`, `Makefile`, CI config), find entry points.
- Trace imports/dependency direction from entry points (pair with `code-graph-analysis` for large repos).
- **Rank before deep-diving:** score components by fan-in/fan-out, complexity, abstraction level, and business criticality; spend most analysis time on the top 10–20% — never treat all modules equally. High-scoring hubs are the candidate engineering gems.
- **Large monorepos:** ask the user to specify a sub-package or core domain to focus on before deep-diving, to avoid context window exhaustion. Survey the top-level map first, then scope.
- **Destination context:** identify the user's **current project** (stack, database, architecture) — usually the working directory the skill was invoked from — so Applied Takeaways can name real tables/modules/libraries instead of generic advice. A quick manifest + `ARCHITECTURE.md` read is enough; do not deep-dive the destination.

### Phase 2: Dissect (the senior lens)
For each genuinely elegant piece of code, stop and explain the problem, why common alternatives are weaker, the trade-offs, and the reusable lesson; when it looks strange or the architecture shifted, reconstruct its evolution with `git log --follow` / `git blame`. Full checklist: `references/perspectives-and-template.md`.

### Phase 3: Teach (produce the report)
- **Prefer the Artifacts system when available** — it renders rich markdown (Mermaid diagrams, tables) and keeps the target project untouched. Otherwise write to `docs/discovery/DISCOVERY-<project-name>.md`, or to the scratchpad / inline for small projects or when the target repo shouldn't gain files.
- **Default mode (digest):** Output five sections: **TL;DR → Best Features → Applied Takeaways for <current project> → Architecture & Key Paths → Main Flow (mermaid)**. Depth of evidence stays the same; only coverage is scoped.
- **Full report mode:** When the user asks for a "full report", "deep analysis", "in-depth", or "complete discovery", cover all 9 perspectives and use the full template (load the reference above).

## 4. Report Template

Full-report mode uses the template in `references/perspectives-and-template.md` (TL;DR, Technical Overview, Best Features, Applied Takeaways, Architecture + Inferred ADRs, Main Flow, Patterns & Gems, Engineering Practices, Top 10, Reading Guide, Anti-Patterns, Questions, Evaluation, Roadmap). Digest mode uses only the five sections listed in Phase 3.

## 5. Anti-Patterns

| ❌ Don't | ✅ Do |
|----------|-------|
| Produce a feature summary of "what the code does". | Explain *why* it was designed this way and the trade-offs made. |
| Cite patterns or files from memory of similar projects. | Verify every path/claim with Glob/Grep/Read before citing it. |
| Read the whole repo linearly and dump everything. | Survey graph-first, deep-dive only the valuable 10%. |
| Give vague advice ("has good tests"). | Point to concrete files and the specific technique they teach. |
| State every finding with the same certainty. | Label major findings **High / Medium / Low** confidence per the evidence behind them. |
| Modify or "fix" the target project during discovery. | Stay read-only; improvements go in the Anti-Patterns section. |
| Give generic takeaways ("you could use RRF too"). | Map every takeaway onto the current project's real stack: name the table, module, or library to change. |
| Skip scoring or the roadmap when the project is small. | Deliver all 9 perspectives in full-report mode; digest mode is the default. |
| Open with dense jargon (attestation schemes, gate names, framework-specific terms) before the reader knows what the project is. | Lead every section with a plain-language TL;DR of the concept, then drop into file names and implementation detail. |
