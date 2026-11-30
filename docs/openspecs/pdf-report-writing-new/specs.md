# Specification: pdf-report-writing

## 1. Deliverables
```
skills/pdf-report-writing/
├── SKILL.md                          # body <= 150 lines
├── references/
│   ├── structure-and-writing.md      # report types, outlines, executive summary, style, citations
│   ├── typography-and-layout.md      # type, spacing, margins, page numbering, breaks, Typst/CSS page setup
│   ├── charts-and-tables.md          # chart choice, action titles, units/sources, colour, table rules
│   └── pdf-engines-and-qa.md         # engines, tagging, PDF/UA, metadata, fonts, QA loop
├── templates/report.typ              # Typst report: cover, roman front matter, arabic body, figures, tables
└── scripts/
    ├── generate_pdf.py               # source -> PDF with the right engine flags
    ├── validate_pdf.py               # metadata, tags, fonts, optional veraPDF
    └── check_layout.py               # page sizes, blank/image-only pages, PNG previews
tests/skills/test_pdf_report_scripts.py
agents/documentation-writer.md, Makefile (test target), README.md, ARCHITECTURE.md
registry.min.json, tests/skills/trigger_cases.json
```

## 2. Requirements
| ID | Requirement |
|---|---|
| R-1 | Step 0: audience, purpose, delivery format (is PDF needed; HTML too?), required standard, the project's existing engine and brand |
| R-2 | NEVER list = the 12 footguns in the discovery doc §5 |
| R-3 | Process: outline -> findings -> executive summary last -> source -> render -> QA loop |
| R-4 | Scripts use only the Python standard library; external tools via `subprocess` with argument lists, never `shell=True` |
| R-5 | `validate_pdf.py` fails on: no title, not tagged, any unembedded font, no text at all; warns on missing language or outline marker, fonts without Unicode map; runs veraPDF when `--ua` and installed |
| R-6 | `check_layout.py` fails when no page has text (image-only PDF); warns on mixed page sizes and pages without text; writes PNG previews for visual review |
| R-7 | `generate_pdf.py` picks the engine from the extension (`.typ` -> typst, `.html` -> weasyprint, else chromium), `--ua` adds PDF/UA-1 flags, clear error when the engine is missing |
| R-8 | Every script: `--help`, exit 0 pass / 1 check failed / 2 usage or missing tool |
| R-9 | Tests cover success and failure paths of parsing, checks and engine selection; tests needing poppler skip when it is absent |

## 3. Acceptance
`make registry`, `make verify` pass (including the new tests); trigger precision/recall for the skill = 1.0; `make install` done by the user.
