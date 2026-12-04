---
name: pr
description: "Use when drafting or updating a pull request description with verification evidence, blast radius, and risk classification. Triggers on pull request description, pr summary, blast radius, two-way door."
allowed-tools: Read, Glob, Grep, Bash
reviewed: 2026-12-04
---

# Pull Request Synthesis Standard

> Make the reviewer's job effortless: prove what changed, why it is safe, how it was verified, and how easily it can be reversed.

## When to Use

- Drafting a PR description or release summary from a completed diff and verification runs.

## Required Sections

1. **Summary & Intent (1–3 bullets):** What changed and why, linking any `docs/openspecs/<task>/` spec.
2. **Clarifying Visual (when structural or multi-step):** Compact Mermaid flowchart, before/after state table, or file-impact table so reviewers grasp the shape in 10 seconds.
3. **Before / After Verification Evidence:** Exact commands executed on the final diff and their observed outcomes (never extrapolate or hide skipped checks).
4. **Blast Radius:** Modules, public interfaces, data schemas, install paths, or consumers affected.
5. **Reversibility (One-Way vs. Two-Way Door):**
   - **Two-way door:** Easily reverted via `git revert` or feature flag (state rollback command/flag).
   - **One-way door:** Irreversible or costly migration/API break (state pre-merge guardrails and rollout steps).

## Anti-Patterns

- Generic boilerplate ("Updated files and fixed bugs") with zero evidence.
- Pasting raw diff dumps instead of a concise blast-radius summary.
- Claiming tests pass without quoting the actual command run after the final edit.

