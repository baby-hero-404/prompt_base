---
name: grill-with-docs
description: "Use when the user runs /grill-with-docs to align an engineering design while inspecting and updating docs/ai/GLOSSARY.md, docs/ai/DOMAIN.md, and ADRs. Only on explicit request."
disable-model-invocation: true
allowed-tools: Read, Write, Edit, Glob, Grep
reviewed: 2026-12-04
---

# /grill-with-docs - Engineering Alignment with Project Docs

$ARGUMENTS

## Purpose

Combine deep Socratic decision-tree alignment with live updates to the repository's Ubiquitous Language (`docs/ai/GLOSSARY.md`), invariants (`docs/ai/DOMAIN.md`), and Architecture Decision Records.

## Behavior

1. **Read project intelligence first:** Load `docs/ai/PROFILE.md`, `docs/ai/DOMAIN.md`, `docs/ai/GLOSSARY.md`, and relevant `docs/ai/adr/` files when present. If `docs/ai/` does not exist, inspect the codebase and ask the user to run `/init-memory` if they want persistent docs.
2. **Apply `grilling` and `domain-modeling` skills:**
   - Walk unresolved architectural branches, failure modes, and data/API boundaries using `grilling`.
   - Challenge new or overloaded terminology against `docs/ai/GLOSSARY.md` using `domain-modeling`.
3. **Persist agreed documentation updates (after user confirmation):**
   - Update `docs/ai/GLOSSARY.md` with newly agreed canonical terms, code symbols, and anti-synonyms.
   - Update `docs/ai/DOMAIN.md` only if a project-wide invariant changed.
   - Record major architectural decisions using `<adr>` tags (or ask the user to run `/record-decision` when hooks are absent).
4. **Handoff to planning:** Once branches and terminology are locked, proceed to `openspec-authoring` if an OpenSpec is needed.
