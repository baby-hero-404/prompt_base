# Proposal: new skill `pdf-report-writing`

## Why
No skill covers writing, laying out, exporting and checking a professional PDF report. Agents produce PDFs with untagged text, missing titles, unembedded fonts, static chart titles and clipped tables. Research: [DISCOVERY-pdf-report-skill.md](../../discovery/DISCOVERY-pdf-report-skill.md).

## What changes
- New skill `skills/pdf-report-writing/`: SKILL.md, 4 references, a Typst report template, 3 stdlib-only scripts (generate, validate, check layout).
- Unit tests for the scripts in `tests/skills/`, run by `make test`.
- `documentation-writer` agent loads the skill; trigger cases; README source row; ARCHITECTURE skill table and counts.

## Decisions (user, 2026-12-01)
| Topic | Decision |
|---|---|
| Name | `pdf-report-writing` |
| Default engine | Typst; keep the project's engine if it has one; WeasyPrint for HTML sources; Chromium via Playwright to reuse web pages |
| Scripts | All three, as drafted; Python standard library only, external tools called by subprocess |
| Accessibility bar | Tagged PDF, title, language, embedded fonts, bookmarks + manual checklist; PDF/UA-1 on request |

## Out of scope
PDF file manipulation (merge, split, forms, OCR); committing binary PDF samples; installing Typst, poppler or veraPDF.
