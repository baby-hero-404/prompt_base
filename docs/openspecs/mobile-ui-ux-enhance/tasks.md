# Tasks: Mobile UI/UX & Audit Enhancement

- [x] T0: Clone & inspect reference repos (`ui-ux-pro-max-skill`, `anthropics/skills`, `vercel-labs/agent-skills`, `taste-skill`, `designed-by-ai/skills`) via direct `git clone --depth 1` into `references/` (the 4 UI/UX repos are not added to `scripts/clone_references.sh`, which only gained an optional folder-name parameter)
- [x] T1: Write `docs/discovery/DISCOVERY-mobile-ui-ux.md` and OpenSpec `docs/openspecs/mobile-ui-ux-enhance/{proposal.md,specs.md,tasks.md}`
- [x] T2: Create `skills/mobile-design/references/{mobile-web-and-pwa.md,mobile-screen-patterns.md,edu-pwa-patterns.md}` and rewrite `skills/mobile-design/SKILL.md`
- [x] T3: Create `skills/ux-ui-pro-max/references/ui-ux-audit.md`, update `references/brief-and-dials.md`, and enhance `skills/ux-ui-pro-max/SKILL.md`
- [x] T4: Add trigger cases in `tests/skills/trigger_cases.json` and update `README.md` discovery table
- [x] T5: Run `make registry`, refresh `docs/ai/manifest.json` checksums, and pass `make verify` (pending user confirmation for `make install`)

## Follow-ups (found in review, 2026-12-01)
- [x] T6: Clone `anthropics/skills` into `references/anthropics-skills/` (direct `git clone`), then fix discovery paths from `references/skills/` to `references/anthropics-skills/`
- [ ] T7: Add commit SHAs and licenses for the 5 sources to `DISCOVERY-mobile-ui-ux.md` section 2
- [ ] T8: Mark discovery section 4 gaps as resolved; rename section 3 columns to Before/After
- [ ] T9: Add one negative trigger case per skill in `tests/skills/trigger_cases.json`
- [ ] T10: Add browser-support caveats (`interactive-widget` Chromium-only, `100vh` fallback) to `mobile-web-and-pwa.md`
- [ ] T11: Decide on `ARCHITECTURE.md` (grep it; update or record "no change")
- [ ] T12: User confirms `make install` (still pending from T5)

## Verification evidence (2026-12-01)
- `make skill-check`: pass, 3 optional-CLI warnings from `pdf-report-writing`
- `scripts/trigger_test.py`: pass, precision and recall 1.00 for both skills (3 cases each, no negatives)
- `SKILL.md` lengths: `mobile-design` 72, `ux-ui-pro-max` 86 (limit 150)
