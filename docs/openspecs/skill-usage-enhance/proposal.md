# Proposal: act on the 2026-12-01 skill usage report

## Why
`docs/reports/skill-usage-2026-12-01.md` recommends archiving 2 skills and the `debugger` agent, and it lists loaded names it cannot explain (`context-management` 37 loads, `python-patterns` 4). The report does not say why those names are unknown, and it does not show which UNUSED-DEPENDED skills are only held up by agents that are never used. The user also asked for a pass over the remaining skills for outdated content.

## What changes
1. **Cleanup (report recommendations):** archive skills `documentation-templates` and `geo-fundamentals`, and the agent `debugger` (only that agent; user decision). Archiving `debugger` leaves `systematic-debugging` referenced by nothing, so it is archived too.
2. **Report script (`scripts/skill_usage.py`):**
   - Explain each loaded name not in `skills/`: `archived` (in `archive/skills/`), `removed YYYY-MM-DD` (deleted in git), or `external`.
   - List UNUSED-DEPENDED skills whose only referrers are agents with 0 uses ("held up only by unused agents").
3. **`context-management` investigation:** removed on purpose in `7f361dd` (2026-11-16); its content lives in the "Context hygiene" and "Token-efficient output" sections of the rule files; the last load was 2026-11-16 from the old installed copy. No restore. Change 2 makes the report say so by itself.
4. **Skill freshness audit:** findings in `specs.md` §3; fixes only for the items the user approves.

## Decisions (user, 2026-12-01)
| Topic | Decision |
|---|---|
| Scope | Cleanup + report script + investigate `context-management` + per-skill audit |
| Agents | Archive only `debugger`; keep the other 4 |
| Finish | `make registry` + `make verify`; no commit, no `make install` |

## Out of scope
Archiving the other UNUSED-DEPENDED skills; alias/rename tracking for renamed skills (only `python-patterns`, and `python-best-practices` is still NEW, so it would not change any recommendation).
