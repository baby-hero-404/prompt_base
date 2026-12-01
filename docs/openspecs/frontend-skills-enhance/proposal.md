# Proposal: Enhance the Frontend/UI Skill Group

## Why
`mobile-ui-ux-enhance` upgraded `mobile-design` and `ux-ui-pro-max` only. The rest of the frontend/UI group has not had the same pass. Findings from the survey (2026-12-01):

| Skill | SKILL.md lines | `reviewed:` | Notes |
|---|---|---|---|
| `react-patterns` | 148 | no | At the 150-line cap; cannot grow without moving content to `references/` |
| `nextjs-best-practices` | 113 | no | 4 references |
| `webapp-testing` | 137 | no | 1 reference |
| `flutter-best-practices` | 109 | no | 6 references; upstream copy in `references/flutter-agent-skill/` |
| `flutter-flame-games` | 137 | no | 2 references; same upstream |
| `stitch-prompt-gen` | 73 | no | Overlaps in purpose with `ux-ui-pro-max` step 1-4 |
| `mobile-design`, `ux-ui-pro-max` | 72 / 86 | yes | Done in the previous spec; carry-over fixes only |

Good ideas to learn from already sit in `references/`: Vercel `react-best-practices`, `composition-patterns`, `react-view-transitions`, `react-native-skills`, `web-design-guidelines` (in `agent-skills/`), Anthropic `frontend-design` and `webapp-testing` (in `skills/`), and `flutter-agent-skill`.

## What changes
1. **Audit** every skill in the group against one checklist (specs.md AUD-1..6) and record results in `design.md`.
2. **Learn**: for each skill, filter upstream ideas with a keep/skip table (rule, source, reason). Rules are rewritten in our own words, ranked by impact, and stored in `references/`.
3. **Restructure** where the audit supports it (merge, split, rename, archive), only through the decision gate below.
4. **Fix carry-over defects** T6-T11 from `mobile-ui-ux-enhance` (clone path, SHA/license, negative trigger cases, browser caveats, `ARCHITECTURE.md`).

## Decisions (user, 2026-12-01)
| Topic | Decision |
|---|---|
| Scope | Frontend/UI group only (the skills above) |
| Sources | Repos already cloned under `references/`; no new clones |
| Change depth | Strong restructure allowed (merge, split, rename, archive) |
| Old defects | Fixed in this round; `make install` still needs explicit user confirmation |

## Decision gate (before any restructure)
Restructures that change a skill name or remove a skill are listed in `design.md` with a recommendation. Nothing is renamed, merged or archived until the user approves that specific item (R4: irreversible).

## Out of scope
- Skills outside the group (`golang-best-practices`, `python-best-practices`, `database-design`, and so on); they get a follow-up spec.
- Cloning new repos, paid APIs, new Python dependencies.
- Copying upstream text verbatim.
