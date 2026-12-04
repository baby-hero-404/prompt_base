---
name: domain-modeling
description: "Use when introducing or renaming domain entities, events, or boundary terms to enforce Ubiquitous Language in docs/ai/GLOSSARY.md. Triggers on domain model, ubiquitous language, glossary, naming drift, entity terminology."
allowed-tools: Read, Write, Edit, Glob, Grep
reviewed: 2026-12-04
---

# Domain Modeling & Ubiquitous Language

> One concept, one canonical name across documentation, code symbols, tests, and conversation.

## When to Use

- Defining new domain entities, value objects, domain events, or state transitions.
- Resolving ambiguous or synonymous terms across modules, specs, or `docs/ai/GLOSSARY.md`.
- Reviewing whether proposed code identifiers drift from established project vocabulary.

## Protocol

1. **Check `docs/ai/GLOSSARY.md` first.** Read existing terms, code symbols, and anti-synonyms before naming anything new. If `docs/ai/` does not exist, inspect the codebase's core types and suggest running `/init-memory` if the project is long-lived.
2. **Challenge synonyms and overloaded words.**
   - Two names for the same concept (for example `lesson` vs `unit` vs `module`): pick one canonical term and record the rejected aliases in `Anti-Synonyms / Notes`.
   - One name covering two distinct states or lifecycles: split them explicitly into distinct glossary entries before writing types or schemas.
3. **Bind terminology to code symbols.** Every glossary term must map to concrete symbol names (`Class`, table, event, module) so prose and code never diverge.
4. **Stress-test edge cases.** Ask how the proposed term behaves across creation, mutation, failure, deletion, and boundary crossings.
5. **Persist agreed changes.** Update `docs/ai/GLOSSARY.md` alongside the spec or code change, and emit an `<adr>` tag (or ask the user to run `/record-decision` when hooks are inactive) if a naming change alters module boundaries.

## Anti-Patterns

- Paraphrasing a known glossary term into verbose mechanical descriptions.
- Introducing a new alias in a new module instead of reusing the canonical term.
- Letting `docs/ai/GLOSSARY.md` lag behind renamed classes, tables, or API payloads.
