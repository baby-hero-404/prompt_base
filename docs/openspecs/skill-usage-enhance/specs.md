# Specification: act on the 2026-12-01 skill usage report

## 1. Deliverables
```
archive/skills/{documentation-templates,geo-fundamentals,systematic-debugging}/   # via make skill-archive
archive/agents/debugger.md                                                         # via make agent-archive (also edits the Agents table in CLAUDE.md, GEMINI.md, AGENTS.md)
scripts/skill_usage.py            # unknown-name status + "held up only by unused agents"
tests/skills/test_skill_usage.py  # success and failure paths for both
registry.min.json                 # make registry
```

## 2. Requirements
| ID | Requirement |
|---|---|
| U1 | Each name under "Loaded names not in `skills/`" shows `archived`, `removed YYYY-MM-DD` (last git deletion of `skills/<name>/SKILL.md`), or `external`. |
| U2 | Summary lists UNUSED-DEPENDED skills whose every referrer is `agent:` or `agent-text:` of an agent with 0 uses. A skill also named by a workflow or skill is not listed. |
| U3 | JSON output carries the same unknown-name status. |
| U4 | Archive moves go through `scripts/skill_archive.py`; trigger cases are parked; `make verify` passes. |

## 3. Skill freshness audit (2026-12-01)
Mechanical pass over all 45 skills (version strings, deprecated terms, broken relative links, `Triggers on`), then a read of each hit in context. "Verify" means confirm against the official source before editing.

### Outdated content (fix candidates)
| Skill | File | Finding | Suggested fix |
|---|---|---|---|
| app-builder | `tech-stack.md` | Titled "(2025)"; `Node.js 23` (non-LTS, end of life); `TypeScript 5.7+`; `Turborepo 2.0`; Auth.js v5 as default | Node.js 24 LTS; drop the year from titles; verify current TypeScript/Turborepo; verify Auth.js status (team moved to Better Auth in 2025) |
| app-builder | `templates/nextjs-{fullstack,saas,static}` | `Next.js 14` while `tech-stack.md` says 16; NextAuth naming | Next.js 16; align auth with `tech-stack.md` |
| app-builder | `templates/{chrome-extension,electron-desktop}` | `React 18` | React 19 |
| app-builder | `templates/{cli-tool,express-api}` | `Node.js 20+` (end of life April 2026); `bcrypt` | Node.js 24+; Argon2id (matches `python-best-practices`) |
| app-builder | `templates/flutter-app` | `Riverpod 2.0` | Riverpod 3 (matches `flutter-best-practices`) |
| app-builder | `templates/nextjs-static` | "Framer Motion" | Motion (renamed late 2024, package `motion`) |
| coding-standards | `SKILL.md` §4 | `Next.js 15+`; `Node.js 22+` / "avoid Node < 22"; "Framer Motion"; Prisma "Rust engine overhead" (Prisma 7 dropped the Rust engine) | Next.js 16; Node.js 24+; Motion; remove the Prisma engine caveat |
| nodejs-best-practices | `SKILL.md` | "(2025)" headings; `Node.js 22+: --experimental-strip-types` (type stripping is unflagged since 22.18/23.6, default in 24); Express shown only as legacy (Express 5 stable since 2024) | Node.js 24 LTS, no flag; note Express 5 |
| mobile-design | `references/decision-trees.md` | `Riverpod 2.0`; "Expo Go for development"; native access "via bridges" | Riverpod 3; Expo development builds; New Architecture (bridgeless, default since React Native 0.76) |
| mobile-design | `references/mobile-debugging.md` | Flipper and "JS Bridge" | React Native DevTools; New Architecture |
| lint-and-validate | `SKILL.md:32` | Looks for `.eslintrc` | `eslint.config.js` (flat config, ESLint 9+) |
| api-patterns, database-design, game-development | headings | "(2025)" in titles; content not dated otherwise | Drop the year or re-research via `/build-skill` (all three are UNUSED-DEPENDED) |

### Broken links
| Skill | File | Finding |
|---|---|---|
| ux-ui-pro-max | `references/design-system-and-checklist.md:86` | Links `references/extended-reference.md` from inside `references/` (should be `extended-reference.md`) |
| openspec-authoring | `references/extended-reference.md:253` | `../new-task/spec.md` is a template placeholder: not a bug |
| python-best-practices | `SKILL.md` | `[T](xs: ...)` is generic syntax, not a link: not a bug |

### No `Triggers on` (no trigger tests run for these)
app-builder, code-graph-analysis, coding-standards, deployment-procedures, jupyter-notebooks, mobile-design, plan-writing, receiving-code-review, subagent-driven-development, testing-patterns, ux-ui-pro-max, verification-before-completion, vulnerability-scanner (and the three archived here).

### Checked, current
golang-best-practices (Go 1.27), nextjs-best-practices (Next 16, React 19.2), flutter-best-practices (Dart 3, Riverpod 3), python-best-practices, vulnerability-scanner (OWASP Top 10:2025), pdf-report-writing, ux-ui-pro-max (WCAG 2.2), react-patterns (React 19), process skills (code-review, code-cleanup, code-simplifier, codebase-cleanup, dead-code-removal, architecture-audit, test-hygiene, explore-codebase, project-memory, rule-enforcement, makefile-standards, openspec-authoring): no version-bound content found.
