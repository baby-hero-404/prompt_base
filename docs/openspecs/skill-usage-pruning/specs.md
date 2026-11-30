# Specification: skill usage, archive, freshness

## 1. Deliverables
```
scripts/skill_usage.py          # report: usage x cost x freshness x dependencies -> recommendation
scripts/skill_archive.py        # archive | restore <name>
archive/skills/                 # archived skills (not installed, not in registry)
scripts/skill_lint.py           # + WARN when a skill is past its review date
scripts/create_skill.py         # template gets `reviewed:`
install.manifest.json           # excludes archive/
Makefile                        # skill-usage, skill-archive, skill-restore
tests/skills/test_skill_usage.py
global_workflows/build-skill.md # restore-then-upgrade; set reviewed:
docs/reports/skill-usage-2026-12-01.md   # first report
README.md, ARCHITECTURE.md, docs/skills-guide.md
.claude/settings.local.json     # local only (gitignored): claudeMdExcludes
```

## 2. Requirements
| ID | Requirement |
|---|---|
| U1 | Read-only on logs; output only skill names, counts, dates, agent names: never message text |
| U2 | Use events: Claude `Skill` tool calls; any agent's tool call that reads `.../skills/<name>/SKILL.md` outside this repo's source folder. Reads of this repo's own `skills/<name>/` count as maintenance, not use |
| U3 | Window `--days` (default 90); report the earliest log date per agent and mark recommendations provisional when history is shorter than the window |
| U4 | Cost: description tokens per session, SKILL.md tokens per load, reference tokens (chars / 4) |
| U5 | Freshness: `reviewed:` date, else last git change; stale after `--stale-days` (default 180) |
| U6 | Dependencies: agent `skills:` frontmatter, workflows, other skills |
| U7 | Recommendation order: NEW (younger than window) > ARCHIVE (0 uses, no dependency) > UNUSED-DEPENDED (0 uses, referenced) > REVIEW (used, stale) > SLIM (used, SKILL.md > 2,500 tokens) > KEEP |
| A1 | Archive refuses when agents, workflows or other skills reference the skill; lists the references |
| A2 | Archive moves trigger cases for the skill into the archived folder; restore puts them back |
| A3 | `archive/` never installed, linted or registered |
| F1 | Lint WARN (not error) past review date; invalid `reviewed:` value is an error |

## 3. Acceptance
Tests for collectors, classification, archive refusal/round trip pass under `make test`; `make verify` passes; first report generated; no skill archived without the user's approval.
