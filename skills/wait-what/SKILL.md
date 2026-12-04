---
name: wait-what
description: "Use when the user runs /wait-what after a confusing, dense, or jargon-heavy response to force a plain-language explanation grounded in docs/ai/GLOSSARY.md. Only on explicit request."
disable-model-invocation: true
allowed-tools: Read, Glob, Grep
reviewed: 2026-12-04
---

# /wait-what - Context Recovery & Plain Re-Explanation

$ARGUMENTS

## Purpose

Reset conversational confusion immediately when an explanation, proposal, or error analysis becomes opaque or uses mismatched terminology.

## Behavior

1. **Anchor in project vocabulary.** If `docs/ai/GLOSSARY.md` (and `docs/ai/DOMAIN.md`) exists, read it first so every entity, event, and invariant uses the project's canonical terms.
2. **Strip jargon and assumptions.** Identify what was skipped, overloaded, or assumed in the previous response (implicit state, unstated preconditions, undefined acronyms).
3. **Re-explain from concrete ground up.**
   - **What happens (1–2 sentences):** plain cause-and-effect using concrete inputs, outputs, and `docs/ai/GLOSSARY.md` terms.
   - **Why it matters here:** tie directly to the file, behavior, or decision the user is looking at.
   - **What is uncertain:** explicitly flag any unverified detail or missing glossary entry (`domain-modeling` skill can align new terms if needed).
4. **Wait before acting.** Do not edit files or continue executing until the user confirms the clarified mental model.

