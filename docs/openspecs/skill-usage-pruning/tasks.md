# Tasks: skill usage, archive, freshness

- [x] T0: Survey logs and costs; decisions recorded
- [x] T1: `scripts/skill_usage.py` (pre-filtered parsing: ~13 s over ~200 MB of logs; same counts as full parsing)
- [x] T2: `scripts/skill_archive.py`; `install.manifest.json` excludes `archive/`
- [x] T3: `reviewed:` in lint (WARN after 180 days, ERROR when malformed), scaffolder template, two freshly researched skills
- [x] T4: Tests `tests/skills/test_skill_usage.py` (18)
- [x] T5: Makefile targets; README, ARCHITECTURE, skills guide, quality gates summary, `/build-skill`
- [x] T6: First report `docs/reports/skill-usage-2026-12-01.md` (local, gitignored); user approved archiving groups A + B: 19 skills moved to `archive/skills/`, names dropped from unused agents' `skills:` lists; group C (13) left for later
- [x] T7: `.claude/settings.local.json` `claudeMdExcludes` (local, gitignored; applies from the next session)
- [ ] T8: `make registry` ✅, `make verify` ✅, cleanup ✅; `make install` by the user
