---
name: pdf-report-writing
description: "Use when writing, laying out, exporting, or checking a professional report delivered as PDF: report structure, executive summary, charts and tables, typography, page numbering, tagged/accessible PDF, Typst or WeasyPrint export. Triggers on pdf report, executive summary, tagged pdf, pdf accessibility, report layout, typst, weasyprint."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
reviewed: 2026-12-01
references: [structure-and-writing.md, typography-and-layout.md, charts-and-tables.md, pdf-engines-and-qa.md]
---

# PDF Report Writing

> **Philosophy:** A report exists so a busy reader can decide. Lead with the conclusion, back every claim with data, and ship a PDF that is tagged, searchable and checked page by page, not just "exported".

Scope: writing, layout, export and QA of reports. Merging, splitting, filling or OCR-ing existing PDFs is a different job.

---

## Step 0: Clarify before writing (MANDATORY)

1. **Reader and decision**: who reads it, what they must decide or do, how much time they have.
2. **Report type**: technical, business/proposal, research/evaluation, audit/compliance, status/progress (outlines in `references/structure-and-writing.md`).
3. **Delivery**: is PDF required? For public web publishing also offer an HTML version (more accessible than any PDF). Paper size, language, brand.
4. **Standard**: tagged PDF is the default bar; PDF/UA-1 when asked for or when publishing for the public sector; PDF/A for archiving.
5. **Existing tooling**: if the project already has a report engine, template or brand fonts, use them. Otherwise default to Typst and `templates/report.typ`.
6. **Data**: one source of truth (CSV, query, notebook output) that generates every number, chart and table.

## NEVER Do (PDF Report Footguns)

1. **Draw text on a canvas or export page images**: no selectable text, no tags. Generate from a semantic source (Typst, HTML, tagged LaTeX).
2. **Ship without title, language and bookmarks** in the PDF metadata.
3. **Leave fonts unembedded or missing glyphs** (Vietnamese diacritics turn into boxes or break on copy). Embed fonts that cover the language.
4. **Write an executive summary that lists chapters** instead of findings, conclusions and recommended actions.
5. **Let numbers disagree** between summary, text, tables and charts.
6. **Use static chart titles** ("Chart 1: Revenue"), omit units or sources, use 3D or many-slice pie charts, or encode meaning by colour alone.
7. **Embed blurry raster charts.** Use vector (SVG/PDF); 300 dpi only when raster is unavoidable.
8. **Skip alt text**, or write useless alt text ("chart.png"). Decorative images become artifacts.
9. **Use tables for layout**, nest tables, drop header rows, or split a long table without repeating its header.
10. **Leave overflow**: clipped tables or figures, a heading alone at the bottom of a page, stray blank pages.
11. **Justify text, set body below 12pt, or use low-contrast grey text.**
12. **Fake headings with bold text or skip levels** (H1 -> H3): contents, bookmarks and tags all break.

## Process

1. **Outline** by report type; agree it with the user for long reports.
2. **Findings first**: write method, findings, discussion, recommendations.
3. **Executive summary last**: conclusion first, key numbers, prioritised actions; about 5–10% of the length; stands alone.
4. **Build the source** from the template: semantic headings, numbered figures and tables placed after their first mention, vector charts with action titles, alt text, units and sources.
5. **Render** with tags, title and language (PDF/UA-1 when required).
6. **QA loop** (below) until clean; then read the PDF once as the target reader.

## Writing Quick Rules

- Short sentences (about 25 words or fewer), active voice, plain words; define acronyms on first use.
- Separate what the data shows (findings) from what it means (discussion) and what to do (recommendations: what, who, by when).
- No new data in conclusions or recommendations; every recommendation traces to a finding.
- Cite every external fact; one citation style throughout.

## Selective Loading Rule

| Task | Load |
|---|---|
| Report outlines by type, executive summary, style, citations, appendices | `references/structure-and-writing.md` |
| Fonts, sizes, spacing, margins, headers/footers, page numbering, page breaks | `references/typography-and-layout.md` |
| Choosing charts, action titles, colour, accessible tables | `references/charts-and-tables.md` |
| Engines (Typst, WeasyPrint, Chromium), tagging, PDF/UA, metadata, fonts, QA tools | `references/pdf-engines-and-qa.md` |
| Starting a new report | `templates/report.typ` |

## Scripts (standard library only; they never install anything)

| Script | Does |
|---|---|
| `python3 packs/pack-specialty/skills/pdf-report-writing/scripts/generate_pdf.py SRC -o OUT [--engine auto/typst/weasyprint/chromium] [--ua]` | Renders with the right engine flags (tags on; PDF/UA-1 with `--ua`) |
| `python3 packs/pack-specialty/skills/pdf-report-writing/scripts/validate_pdf.py OUT [--ua] [--json]` | Title, tags, embedded fonts, Unicode maps, text, language/outline markers; veraPDF when `--ua` |
| `python3 packs/pack-specialty/skills/pdf-report-writing/scripts/check_layout.py OUT [--out DIR] [--dpi 60]` | Page sizes, empty or image-only pages, PNG previews to inspect |

Exit codes: 0 pass, 1 a check failed, 2 usage error or missing tool. Run them with the paths shown (installs rewrite `python3 packs/pack-specialty/skills/` to the installed skill folder); paths are not relative to the user's project.

Optional CLI: typst
Optional CLI: weasyprint
Optional CLI: pdfinfo
Optional CLI: verapdf

Tools come from the user's system or project environment (Typst binary; poppler-utils for `pdfinfo`, `pdffonts`, `pdftotext`, `pdftoppm`; veraPDF for PDF/UA). Ask before installing any of them.

## Task Progress (QA loop)

- [ ] Step 0 answered; outline agreed
- [ ] Summary numbers match tables and charts; every figure and table is referenced in the text
- [ ] NEVER list checked against the source
- [ ] **Run:** `generate_pdf.py` -> `validate_pdf.py` (no FAIL) -> `check_layout.py` -> open every preview PNG and look for clipped content, orphan headings, blank pages -> fix -> repeat
- [ ] PDF/UA requested: `validate_pdf.py --ua` passes veraPDF, then manual checks: alt text meaning, reading order, complex table headers
- [ ] Report what was checked automatically and what was checked by eye; never claim "accessible" or "PDF/UA compliant" from tools alone

> If the reader stops after page one, they should still know what to do.
