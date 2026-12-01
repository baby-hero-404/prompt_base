# Specifications: Frontend/UI Skill Group Enhancement

## Audit checklist (applied to every skill in the group)
- **AUD-1** Frontmatter valid; `description` starts with "Use when" and has `Triggers on:`; `reviewed:` set.
- **AUD-2** `SKILL.md` body <= 150 lines; depth lives in `references/`.
- **AUD-3** Every path and cross-skill name resolves (`scripts/skill_contract.py`).
- **AUD-4** At least 3 positive and 1 negative trigger case in `tests/skills/trigger_cases.json`.
- **AUD-5** Rules are ranked (critical, high, medium) and each has a wrong/right example or a check.
- **AUD-6** No duplicated content between two skills; one owner per topic, others link to it.

## Functional requirements
- **REQ-1 (React + Next.js merge, decision A):** `react-nextjs-best-practices` replaces `react-patterns` and `nextjs-best-practices`; the merged `SKILL.md` keeps `SKILL.md` <= 150 lines. A ranked rule index (waterfalls, bundle size, re-renders, composition, view transitions) is added under `references/`, filtered from Vercel `react-best-practices`, `composition-patterns`, `react-view-transitions`.
- **REQ-2 (Next.js content):** the merged skill adds caching and data-fetching footguns found in the audit and has no duplicated React 19 content.
- **REQ-3 (Web testing split, decision C):** `webapp-testing` keeps testing only and fixes the missing `scripts/playwright_runner.py` reference (ship the script or remove the row); new `webapp-audit` owns the running-app audit. `webapp-testing` adds a "recon first, then act" flow and server-lifecycle handling, filtered from Anthropic `webapp-testing`, plus the 390/768/1024/1440 viewport matrix from `ui-ux-audit.md`.
- **REQ-4 (Flutter):** `flutter-best-practices` and `flutter-flame-games` are diffed against `references/flutter-agent-skill/`; accepted differences are merged, rejected ones are recorded in `design.md`.
- **REQ-5 (Design skills):** `ux-ui-pro-max` absorbs the Anthropic `frontend-design` ideas not yet present (record which in `design.md`). `stitch-prompt-gen` is merged into it as `references/stitch-prompts.md` (decision B) and archived.
- **REQ-6 (Native RN):** `react-native-skills` rules are added to `mobile-design` (or its reference) only if missing; no duplicate files.
- **REQ-7 (Carry-over fixes):** T6-T11 from `mobile-ui-ux-enhance/tasks.md` are completed, and the `reviewed:` date is set on every touched skill.

## Non-functional requirements
- **NFR-1** `make skill-check`, `scripts/trigger_test.py` (>= 90% precision and recall, no regressions on other skills), `make registry`, and `make verify` pass.
- **NFR-2** Each skill change is its own commit-sized unit; the diff for one skill is reviewable alone.
- **NFR-3** Every restructure is reversible: archived skills go to the existing archive location, never deleted (R4).
- **NFR-4** Provenance: `design.md` has a table of source repo, commit SHA, license, and the rules adopted from it.
