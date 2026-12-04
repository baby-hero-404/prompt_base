---
name: retro
description: "Use when the user runs /retro to audit the finished session for environment friction, stale docs, weak tests, or tooling gaps ranked by severity. Only on explicit request."
disable-model-invocation: true
allowed-tools: Read, Glob, Grep, Bash
reviewed: 2026-12-04
---

# /retro - Post-Session Operational Audit

$ARGUMENTS

## Purpose

Turn friction encountered during a session into concrete, prioritized improvements to steering docs, tests, and tooling—without inventing imaginary problems.

## Behavior

1. **Inspect empirical session evidence:** Review the current diff (`git status --short`, `git diff HEAD`), recent test/lint failures, stale memory checks (`python3 tools/memory_stale.py --root .` when present), and any manual workarounds needed.
2. **Audit four friction categories:**
   - **Steering & Docs:** contradictory, missing, or stale rules in `AGENTS.md`, `docs/ai/`, or `SKILL.md` files.
   - **Test & Gate Blind Spots:** assertions that missed a real bug, slow feedback loops, or un-gated invariants.
   - **Tooling & Environment:** brittle scripts, missing `--help`/exit codes, or unclear CLI errors.
   - **Domain Terminology:** repeated phrasing or naming confusion missing from `docs/ai/GLOSSARY.md`.
3. **Rank findings by severity (`P0` blocker, `P1` high friction, `P2` polish):** Cite exact `file:line` or command evidence and propose the smallest concrete fix for each. If the session ran cleanly with no notable friction, say so plainly.
4. **Wait for approval** before editing files outside the active task.

