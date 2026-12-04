---
name: writing-for-agents
description: "Use when authoring or refactoring AGENTS.md rules, SKILL.md instructions, or agent-facing documentation for token efficiency and progressive disclosure. Triggers on writing for agents, author skill, refactor agents md, prompt token hygiene."
allowed-tools: Read, Glob, Grep
reviewed: 2026-12-04
---

# Writing for Agents

> Agent instructions compete for finite context. Every line must earn its tokens through clarity, verifiability, and progressive disclosure.

## Core Principles

1. **Frontmatter drives discovery:** Keep `SKILL.md` `description` concise (< 250 characters when possible), starting with `"Use when ..."` and ending with distinct `"Triggers on ..."` keywords that do not collide with unrelated skills.
2. **Progressive disclosure:** Keep `SKILL.md` bodies under 150 lines; move long checklists, templates, and deep examples into `references/<topic>.md` loaded on demand.
3. **Full technical words (BPE token hygiene):** Never invent abbreviations (`impl`, `cfg`) or ASCII arrow chains in prose; modern BPE tokenizers split unfamiliar abbreviations into more tokens than full words.
4. **Respect invocation boundaries (Non-Nesting Invariant):** User-invoked skills (`disable-model-invocation: true` plus <!-- contract:ignore -->`agents/openai.yaml`<!-- /contract:ignore -->) may invoke model-invoked skills or scripts, never other user-invoked skills. Mark user suggestions explicitly (`ask the user to run /...`).
5. **Test against mechanical gates:** Verify every path, tool name, and skill reference against `scripts/skill_lint.py`, `scripts/trigger_test.py`, and `scripts/skill_contract.py`.

## Anti-Patterns

- Duplicating global rules (`R1`–`R11`) inside individual skills.
- Burying mandatory constraints inside deep reference files instead of `SKILL.md`.
- Vague aspirations ("write clean code") instead of observable, checkable behaviors.
