# Proposal: Enhance Mobile UI/UX, PWA Layout, and Audit Skills

## Why
`prompt_base` already includes `ux-ui-pro-max` (design intelligence database, Three Dials, craft rules) and `mobile-design` (native iOS/Android, React Native, Flutter). However, neither skill thoroughly covers:
1. Mobile Web & PWA layout mechanics (`100dvh`, `env(safe-area-inset-*)`, virtual keyboard handling, touch-only media queries, offline/install UX).
2. A structured UI/UX Audit workflow (`file:line` compliance review across accessibility, responsiveness, forms, and visual consistency).
3. A unified 7-step UI/UX workflow connecting `ux-ui-pro-max` and `mobile-design`, including two-pass design planning and UX copy rules.
4. Dedicated Edu PWA mobile patterns (lesson player, quiz interaction, progress/streak UI, offline download/sync states).

Research and source verification: [DISCOVERY-mobile-ui-ux.md](../../discovery/DISCOVERY-mobile-ui-ux.md).

## What changes
- **Clone the 4 UI/UX reference repos by hand** (`anthropics/skills` into `references/anthropics-skills/`, `designed-by-ai/skills` into `references/designed-by-ai-skills/`, plus `ui-ux-pro-max-skill` and `taste-skill`) with `git clone --depth 1 <url> references/<name>`. `scripts/clone_references.sh` only gained an optional folder-name parameter (`${2:-...}`); the 4 repos are not added to it. The older duplicate clone at `references/skills/` was deleted; discovery paths cite `references/anthropics-skills/`.
- **Enhance `skills/mobile-design/`**:
  - Rewrite `SKILL.md` (<=150 lines) with `Triggers on:` keywords, `reviewed: 2026-12-01`, Mobile Web/PWA + Native scope, Step 0, expanded NEVER Do list (covering web/PWA + RN/Flutter footguns), selective loading table, and task checklist.
  - Add `references/mobile-web-and-pwa.md`, `references/mobile-screen-patterns.md`, and `references/edu-pwa-patterns.md`.
- **Enhance `skills/ux-ui-pro-max/`**:
  - Update `SKILL.md` (<=150 lines) with `Triggers on:` keywords, `reviewed: 2026-12-01`, the 7-step UI/UX workflow, two-pass design plan guidance, link to `mobile-design` skill, and UI/UX Audit mode.
  - Update `references/brief-and-dials.md` with an Edu PWA dial preset, two-pass design plan template, and UX microcopy rules.
  - Add `references/ui-ux-audit.md` with Web & Mobile UI/UX Audit rules and `file:line` output contract.
- **Wire tests & docs**:
  - Add trigger test cases for `mobile-design` and `ux-ui-pro-max` in `tests/skills/trigger_cases.json`.
  - Update `README.md` discovery table and `ARCHITECTURE.md` mobile skill note if needed; update `registry.min.json` and `docs/ai/manifest.json` checksums.

## Decisions (user, 2026-12-01)
| Topic | Decision |
|---|---|
| Skill structure | Enhance `mobile-design` and `ux-ui-pro-max` in place |
| Platform scope | Both Mobile Web / PWA and Native (React Native, Flutter, iOS, Android) |
| Content scope | Mobile-first layout patterns + Web Design Guidelines UI/UX Audit + 7-step workflow + reference repo analysis |
| Edu PWA | Dedicated pattern & screen guide (`edu-pwa-patterns.md`) + dial preset |

## Risks
| Risk | Mitigation |
|---|---|
| Upstream repos change, so findings go stale | Record commit SHAs in the discovery doc |
| Copying upstream text or licenses | Re-express rules in our own words; record licenses |
| Trigger overlap with `flutter-best-practices` or `webapp-testing` | Negative trigger cases (NFR-3) |
| Skill bodies grow past the budget | The 150-line gate in `make skill-check` |

## Out of scope
- Adding a paid external API integration (e.g., Sleek API / `SLEEK_API_KEY`).
- Rebuilding `ux-ui-pro-max/assets/*.csv` database schemas or adding Python dependencies.
- Creating new standalone skills that overlap with `ux-ui-pro-max` or `mobile-design`.

