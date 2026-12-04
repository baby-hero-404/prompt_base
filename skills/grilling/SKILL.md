---
name: grilling
description: "Use when conducting a Socratic decision-tree interview to resolve requirements, failure modes, and boundaries before writing specs or code. Triggers on grilling, decision tree interview, stress test requirements, edge case alignment."
allowed-tools: Read, Glob, Grep
reviewed: 2026-12-04
---

# Grilling — Socratic Decision-Tree Alignment

> Never assume unstated requirements. Walk every branch of the decision tree until ambiguity is zero.

## When to Use

- Before mutating files or authoring specs for non-trivial features, refactors, or migrations (Rule R5).
- Invoked directly by `/grill-me`, `/grill-with-docs`, or whenever hidden assumptions risk building the wrong system.

## Protocol

1. **Explore before interrogating (R6):** Read relevant files, `docs/ai/DOMAIN.md`, `docs/ai/GLOSSARY.md`, and existing tests first. Never ask questions whose answers already exist in the repo.
2. **Map the decision tree:** Identify every unresolved architectural branch across:
   - Inputs, invariants, and state transitions
   - Failure modes and error-path behavior (one concrete decision per distinct error branch)
   - Security, permission, and data-ownership boundaries
   - Backward compatibility, migration, and rollback paths
3. **Ask focused, high-leverage questions:**
   - Walk branches systematically (2–4 concise questions per turn, or structured multiple-choice options with a recommended default and rationale).
   - Challenge vague words ("fast", "safe", "automatically") until concrete thresholds or rules are agreed.
4. **Stop condition:** Do not emit implementation code or finalize plans until every open branch is explicitly resolved or deferred as a stated Non-goal / Assumption.

## Anti-Patterns

- Asking 3 superficial questions ("What color? What filename?") just to satisfy a checkbox.
- Guessing silent defaults on data loss, security boundaries, or breaking contracts.
- Writing implementation edits before the user resolves open branches.

