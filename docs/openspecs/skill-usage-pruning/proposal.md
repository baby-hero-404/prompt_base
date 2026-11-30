# Proposal: skill usage statistics, archiving and freshness

## Why
The repo ships 64 skills to three agents. A survey of local logs (2026-12-01) showed most skills were never loaded, while every skill's description costs tokens in every session (about 2.6k tokens for all descriptions) and a few heavy skills cost far more when they load. Nothing measured usage, so unused skills could not be told apart from useful ones, and nothing flagged skills whose content had gone stale.

In this repo, Claude Code also loads `CLAUDE.md` twice (the user-level copy installed from this repo, and the project file), which costs several thousand tokens per session.

## What changes
1. `scripts/skill_usage.py` (read-only, standard library): counts skill loads per agent from local logs (Claude Code transcripts, Codex sessions, Antigravity transcripts), separates real use from maintenance reads of this repo's sources, adds cost, freshness and dependency data, and recommends KEEP / NEW / SLIM / REVIEW / UNUSED-DEPENDED / ARCHIVE. Output: Markdown report (counts and dates only, no conversation text) or JSON.
2. `scripts/skill_archive.py archive|restore <name>`: moves a skill between `skills/` and `archive/skills/` with `git mv`, parks its trigger cases with it, refuses when agents, workflows or other skills still reference it. `archive/` is excluded from install, registry and lint.
3. Freshness: optional `reviewed: YYYY-MM-DD` frontmatter (fallback: last git change); `make verify` warns, never fails, past 180 days. New skills get `reviewed:` from the scaffolder; `/build-skill` sets it and restores archived skills before upgrading them.
4. This repo only: `.claude/settings.local.json` excludes the project `CLAUDE.md` (identical to the installed `~/.claude/CLAUDE.md`).

## Decisions (user, 2026-12-01)
| Topic | Decision |
|---|---|
| Logs | Claude + Codex + Gemini side (on this machine: Antigravity) |
| Unused skills | Archive, never delete; revive through `/build-skill` (re-research) |
| Window | 90 days |
| Freshness | `reviewed:` frontmatter + WARN in `make verify` |
| Extra | Stop the duplicate `CLAUDE.md` load |

## Out of scope
Archiving any skill automatically: the report recommends, the user approves each move. Duplicate `GEMINI.md` / `AGENTS.md` loads in Gemini or Codex.
