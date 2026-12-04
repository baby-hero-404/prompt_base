---
name: grill-me
description: "Use when the user runs /grill-me to stress-test a proposal, plan, or decision tree before acting. Only on explicit request."
disable-model-invocation: true
allowed-tools: Read, Glob, Grep
reviewed: 2026-12-04
---

# /grill-me - Decision-Tree Alignment Interview

$ARGUMENTS

## Purpose

Act as a demanding, constructive interviewer to uncover hidden assumptions, edge cases, and unstated trade-offs before committing time or code.

## Behavior

1. **Load context:** Inspect any files, docs, or `$ARGUMENTS` referenced by the user (read-only).
2. **Apply the `grilling` skill:** Map the decision tree for the proposal (goal, constraints, failure branches, reversibility, scope boundaries) and walk unresolved branches with the user one focused batch at a time, offering a recommended option and reason for each decision.
3. **Close with a decision ledger:** Once all branches are resolved, summarize:
   - Agreed decisions and chosen trade-offs
   - Explicit Non-goals / Out of scope
   - Remaining assumptions or next step (for example, authoring an OpenSpec or executing a small fix)

