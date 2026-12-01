# Tasks: Frontend/UI Skill Group Enhancement

## Phase 0: Carry-over fixes (from mobile-ui-ux-enhance T6-T11)
- [x] T0a: Re-run `scripts/clone_references.sh` (creates `references/anthropics-skills/`); fix discovery paths from `references/skills/` — cloned `anthropics/skills` into `references/anthropics-skills/` only (did not re-run the whole script, which would `git pull` every repo); discovery paths fixed. The old duplicate `references/skills/` was deleted after you approved
- [x] T0b: Add commit SHAs and licenses for the sources to the discovery doc and to `design.md` — SHAs and licenses added to discovery section 2 (MIT x4, Apache-2.0 for Anthropic skills)
- [x] T0c: Mark discovery section 4 gaps resolved; rename section 3 columns to Before/After — done
- [x] T0d: Add one negative trigger case each for `mobile-design` and `ux-ui-pro-max` — added two negative cases (python and database prompts) that must not trigger either skill; trigger test passes
- [x] T0e: Add browser-support caveats to `mobile-web-and-pwa.md` (`interactive-widget` Chromium-only, `100vh` fallback) — `100vh` fallback and Chromium-only `interactive-widget` caveat added
- [x] T0f: Decide on `ARCHITECTURE.md` (it lists both skills at lines 98-99; update only if names or groups change) — no change needed: `ARCHITECTURE.md` lines 98-99 list the skills by name and group, and neither changed

## Phase 1: Audit (read-only)
- [x] T1: Run AUD-1..6 on the six skills; fill the audit table in `design.md`
- [x] T2: Fill the source keep/skip table in `design.md`

## Phase 2: Decision gate
- [x] T3: Present options A-D with audit evidence; record the user's answer per item in `design.md`

## Phase 3: Apply (one skill per step; run `make skill-check` and `scripts/trigger_test.py` after each)
- [x] T4: Merge into `react-nextjs-best-practices`; archive the two old skills (REQ-1, REQ-2) — `SKILL.md` 115 lines; new `references/react-core.md` holds the generic React rules; old trigger cases repointed; `app-builder` and `ARCHITECTURE.md` updated; dropped the old "Modern UI Architecture" section (glassmorphism, `active:scale-95` on every button) because it contradicts the anti-slop rules in `ux-ui-pro-max`; `make skill-check` passes
- [x] T5: Split `webapp-testing` / `webapp-audit`; fix the missing `scripts/playwright_runner.py` (REQ-3) — `webapp-testing` no longer lists a script that never existed; Playwright `webServer` replaces `with_server.py`; new `webapp-audit` (61 lines); 4 trigger cases added; removed the `flaky test` trigger that collided with `test-hygiene`
- [x] T6: `flutter-best-practices` + `flutter-flame-games` (REQ-4) — added `references/platform-channels.md` and `reviewed:`; other upstream references skipped (ours are newer); 2 trigger cases added
- [x] T7: Merge `stitch-prompt-gen` into `ux-ui-pro-max` and archive it; add `frontend-design` ideas (REQ-5) — `references/stitch-prompts.md` created (SKILL body + phase templates), stitch triggers moved, 3 trigger cases added, old skill archived; no further `frontend-design` ideas to add
- [x] T8: `mobile-design` RN additions if missing (REQ-6) — added native navigators and `contentInsetAdjustmentBehavior` rules

## Phase 4: Close
- [x] T9: `make registry`, refresh `docs/ai/manifest.json`, update `README.md` and `ARCHITECTURE.md` if needed — `ARCHITECTURE.md` count 52, Web and Testing rows updated; `README.md` needs no change
- [x] T10: `make verify` passes; report evidence here — `make verify` exit 0 on 2026-12-01 (audit, 3 unit suites, skill-check, memory fresh); skills now 52; `SKILL.md` lines: react-nextjs 115, webapp-testing 129, webapp-audit 61, ux-ui-pro-max 86, mobile-design 72, flutter-best-practices 111, flutter-flame-games 138 (limit 150)
- [ ] T11: User confirms `make install` (not run without approval)
