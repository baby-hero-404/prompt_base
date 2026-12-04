---
name: subagent-driven-development
description: "Use when executing implementation plans with independent tasks in the current session."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
reviewed: 2026-12-04
---

# Subagent-Driven Development

Execute plan by dispatching a fresh subagent per task, and enforcing the two-stage review using the `verification-before-completion` skill.

**Why subagents:** Delegate independent tracer-bullet chunks to specialized workers with strict context isolation (`fork_context=false`). Never pass parent session history—construct a bounded, self-contained task packet containing only the chunk text, target paths, and verification criteria.

**Core principle:** Clean `fork_context=false` subagent per dependency-frontier chunk + `tdd-workflow` + `verification-before-completion` = fast, isolated execution

## When to Use

- Have an OpenSpec `tasks.md` with vertical tracer-bullet chunks and `Depends on:` DAG edges
- Independent chunks sit on the current unblocked dependency frontier
- Want clean context isolation (or parallel git worktrees when multiple chunks edit files concurrently)

**vs. Inline Execution:**
- Strict `fork_context=false` per chunk (zero conversational baggage)
- Dependency-frontier batching across unblocked DAG nodes (with optional git worktrees for concurrent edits)
- Two-stage review after each chunk (`verification-before-completion`)

## The Process

```
1. Read tasks.md, build the dependency graph from `Depends on:` edges
2. FOR EACH unblocked dependency frontier:
   a. Dispatch implementer subagent(s) (`fork_context=false`, optional git worktree for concurrent writers)
   b. Require vertical `tdd-workflow` (failing test -> minimal code -> green -> refactor)
   c. Handle implementer status (DONE / DONE_WITH_CONCERNS / BLOCKED / NEEDS_CONTEXT)
   d. Trigger `verification-before-completion` (two-stage conformance + quality review)
   e. If verification fails -> implementer fixes -> re-verify; merge worktree if used
   f. Tick checkboxes in tasks.md and advance to newly unblocked frontier chunks
3. After all chunks -> final `code-review` (two-axis diff review)
```

## Handling Implementer Status

**DONE:** Proceed to spec compliance review.

**DONE_WITH_CONCERNS:** Read concerns before proceeding. If about correctness/scope, address first. If observations, note and proceed.

**NEEDS_CONTEXT:** Provide missing context and re-dispatch.

**BLOCKED:** Assess the blocker:
1. Context problem → provide more context, re-dispatch
2. Needs more reasoning → re-dispatch with more capable model
3. Task too large → break into smaller pieces
4. Plan itself wrong → escalate to user

**Never** ignore an escalation or force retry without changes.

## Implementer Prompt Template

```
You are implementing Task N: [task name]

## Task Description
[FULL TEXT of task from plan - paste it, don't make subagent read file]

## Context
[Scene-setting: where this fits, dependencies, architectural context]

## Before You Begin
If you have questions about requirements, approach, dependencies, or anything
unclear — ask them now. Raise any concerns before starting work.

## Your Job
1. Implement exactly what the task specifies
2. Write tests (following TDD if task says to)
3. Verify implementation works
4. Commit your work
5. Self-review (completeness, quality, discipline, testing)
6. Report back

## When You're in Over Your Head
It is always OK to stop and say "this is too hard for me."
Bad work is worse than no work.

## Report Format
- **Status:** DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT
- What you implemented
- What you tested and test results
- Files changed
- Self-review findings
- Any issues or concerns
```

## Spec Reviewer Prompt Template

```
You are reviewing whether an implementation matches its specification.

## What Was Requested
[FULL TEXT of task requirements]

## What Implementer Claims They Built
[From implementer's report]

## CRITICAL: Do Not Trust the Report
The implementer may be incomplete, inaccurate, or optimistic.
You MUST verify everything independently.

**DO NOT:** Take their word, trust claims, accept their interpretation
**DO:** Read actual code, compare to requirements line by line

Report:
- ✅ Spec compliant (if everything matches after code inspection)
- ❌ Issues found: [list what's missing or extra, with file:line references]
```


## Extended References
For less-frequently-needed detail, see [`references/extended-reference.md`](references/extended-reference.md):
- Code Quality Reviewer Template
- Red Flags
- Integration
