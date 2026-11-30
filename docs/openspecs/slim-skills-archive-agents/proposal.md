# Proposal: slim two heavy skills, archive unused agents

## Why
The usage report of 2026-12-01 marks `ux-ui-pro-max` and `explore-codebase` SLIM: both are used, and both load about 2.5–3k tokens of SKILL.md every time. Of the 14 agents only `debugger` was used (once) in 90 days, while every agent's description is loaded by Claude Code and listed in the Agents table of the rule files.

## What changes
1. Move detail out of the two SKILL.md files into `references/` (nothing deleted; SKILL.md keeps the rules and a loading table).
2. `skill_usage.py` reports agents (uses, description tokens, references, recommendation); `skill_archive.py` archives and restores agents (`archive/agents/`), removing or re-adding their row in the Agents table of `CLAUDE.md`, `GEMINI.md`, `AGENTS.md`.
3. Archive 9 agents no workflow needs: devops-engineer, documentation-writer, explorer-agent, mobile-developer, orchestrator, performance-optimizer, security-auditor, seo-specialist, test-engineer. Keep `debugger` and the four that `/create` and `/orchestrate` call (backend-specialist, database-architect, frontend-specialist, project-planner).

## Decisions (user, 2026-12-01)
| Topic | Decision |
|---|---|
| Agents to archive | The 9 not needed by any workflow |
| Rule files | Edit the Agents table in all three, identically |
| Tooling | Extend the usage report and the archive tool to agents |

## Out of scope
Archiving `/create` and `/orchestrate`; group C skills.
