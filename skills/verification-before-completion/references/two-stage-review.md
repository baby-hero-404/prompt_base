# Code Review: Two-Stage & Two-Axis Dispatch

## Overview

Dispatch reviewers with precisely crafted, fresh-context packets (`fork_context=false`) — never your session's full history.

**Core principle:** Separate **Conformance** (did we build what was requested?) from **Standards & Quality** (is it clean, smell-free, and tested?).

## When to Request Review

**Mandatory:**
- After each task in `subagent-driven-development`
- After completing a feature or fix (`code-review`)
- Before merge to main

## Dispatch Modes

1. **Two-Axis Parallel Dispatch (`code-review`, preferred when available):** Launch Axis A (Standards, Smells & Diff Scope) and Axis B (Conformance against the active OpenSpec excerpt or user request) concurrently in independent `fork_context=false` subagents, then consolidate.
2. **Two-Stage Sequential Dispatch (`subagent-driven-development` or fallback when parallel dispatch is unavailable):**
   - **Pass 1 / Stage 1 — Conformance:** Verify against the bounded spec/request criteria first; fix gaps before proceeding.
   - **Pass 2 / Stage 2 — Standards & Quality:** Verify code cleanliness, smells, edge cases, and tests.
   - When falling back sequentially in the current context, attribute findings per axis and disclose `sequential fallback: <reason>`.

## How to Request (Dispatch Instructions)

**1. Get git SHAs:**
```bash
BASE_SHA=$(git rev-parse HEAD~1)  # or origin/main
HEAD_SHA=$(git rev-parse HEAD)
```

**2. Dispatch reviewer with context:**
- `{WHAT_WAS_IMPLEMENTED}` — What you just built
- `{PLAN_OR_REQUIREMENTS}` — What it should do
- `{BASE_SHA}` — Starting commit
- `{HEAD_SHA}` — Ending commit

**3. Act on feedback:**
- Fix Critical issues immediately
- Fix Important issues before proceeding
- Note Minor issues for later
- Push back if reviewer is wrong (with reasoning)

## Quick Review Checklist

### Spec Compliance
- [ ] All requirements from the plan implemented
- [ ] Nothing extra built that wasn't requested (YAGNI)
- [ ] No requirements misinterpreted

### Code Quality (Critical Review Framework)

Focus strictly on deficiencies, required improvements, and potential risks. Avoid positive affirmations.

1. **Key Changes & Impacts**: Check for regressions, conflicts, or unwanted behavior alterations.
2. **Clarity Deficiencies**: Pinpoint obscure logic, excessive nesting, long methods, and "magic" values. Suggest concrete refactorings.
3. **Comments and Naming**: Identify misleading/terse names, missing comments for complex logic, and redundant comments.
4. **Complexity Reduction**: Highlight overly complex logic/structures. Suggest simpler alternative approaches.
5. **Bug Risks & Edge Cases**: Enumerate off-by-one errors, unhandled states, resource mismanagement, concurrency issues, and security vulnerabilities.
6. **Best Practices Violations**: Flag anti-patterns, hardcoded configs, inefficient algorithms, and poor error handling.
7. **Testing & Follow-up**: Ensure unit tests cover new code, edge cases are tested, and tests pass (verified). If this is a follow-up review, verify previously requested changes and provide a strict Merge Decision (Yes / Yes with minor changes / No).
