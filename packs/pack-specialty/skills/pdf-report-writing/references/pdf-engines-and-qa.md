# PDF Engines, Accessibility & QA

Sources: PDF/UA-1 (ISO 14289-1) and PDF/UA-2 (ISO 14289-2), Matterhorn Protocol, PDF Association Tagged PDF Best Practice Guide, veraPDF docs, Typst 0.14 changelog, WeasyPrint API reference, Playwright `page.pdf` docs, GOV.UK accessible documents guidance.

## 1. Choosing an Engine

| Engine | Use when | Tagging / standards | Needs |
|---|---|---|---|
| **Typst** (default) | New reports; text, tables and charts from data; fast rebuilds | Tagged PDF by default since 0.14; `--pdf-standard ua-1` exports PDF/UA-1 and reports accessibility errors; PDF/A via `--pdf-standard a-2b` etc. (PDF/A and PDF/UA cannot be combined; PDF/UA-2 not yet supported) | Single `typst` binary |
| **WeasyPrint** | Source is already HTML/CSS; team knows CSS Paged Media | `--pdf-variant pdf/ua-1` is supported but experimental and not guaranteed valid: always validate | Python package + Pango system libraries |
| **Chromium via Playwright** | Reusing web dashboards or JS charts | `page.pdf(tagged=True, outline=True)` (Playwright 1.42+, Chromium only); basic tags, not PDF/UA | Browser download |
| LaTeX / Quarto | Existing LaTeX/Quarto projects; heavy maths | Tagging depends on the toolchain version; validate | TeX distribution / Quarto |
| Word / InDesign | The organisation's workflow is already there | Good tags when built with real styles; export with "tagged PDF" on | Desktop software |

Avoid for new reports: low-level canvas libraries (they place text at coordinates with no structure) and printing a web page to PDF from the browser menu.

Keep the project's existing engine unless it cannot meet the required standard; say so before switching.

## 2. What a Well-Formed PDF Contains

| Requirement | How to get it |
|---|---|
| Real, selectable text | Semantic source; never image-only pages |
| Tag tree (headings, paragraphs, lists, tables, figures) | Engine tagging on; real headings, lists and tables in the source |
| Document title shown in the window (not the filename) | Typst `set document(title: ...)`; HTML `<title>`; WeasyPrint uses `<title>` |
| Document language | Typst `set text(lang: "vi")`; HTML `<html lang="vi">` |
| Bookmarks (outline) | Generated from headings (Typst default; Playwright `outline=True`) |
| Embedded fonts with Unicode mapping | Use real font files; avoid fonts that lack a ToUnicode map |
| Alt text on informative images; decorative content as artifacts | `alt:` / `alt=""` as appropriate; headers, footers and rules marked as artifacts by the engine |
| Logical reading order | Single column; source order = reading order |
| Table headers | Typst `table.header`, HTML `<th scope>` |
| Links with meaningful text | "Download the data (CSV, 2 MB)", not "click here" |

GOV.UK guidance: HTML is the most accessible format; a PDF cannot be made fully accessible for every assistive technology user. For public-facing documents offer an HTML version too.

## 3. Generating

```bash
# Typst: tagged by default
python3 packs/pack-specialty/skills/pdf-report-writing/scripts/generate_pdf.py report.typ -o report.pdf
python3 packs/pack-specialty/skills/pdf-report-writing/scripts/generate_pdf.py report.typ -o report.pdf --ua          # PDF/UA-1
# HTML via WeasyPrint, or via Chromium (Playwright from the project's environment)
python3 packs/pack-specialty/skills/pdf-report-writing/scripts/generate_pdf.py report.html -o report.pdf --engine weasyprint --ua
python3 packs/pack-specialty/skills/pdf-report-writing/scripts/generate_pdf.py report.html -o report.pdf --engine chromium
```

Pass custom fonts with `--font-path fonts/` (Typst). The script prints the exact command it runs.

## 4. QA Loop

| Step | Tool | Catches |
|---|---|---|
| 1. Metadata and structure | `python3 packs/pack-specialty/skills/pdf-report-writing/scripts/validate_pdf.py report.pdf` (`pdfinfo`, `pdffonts`, `pdftotext`) | Missing title, untagged, missing structure tree, unembedded fonts, no Unicode map, image-only output, missing language/outline markers |
| 2. Standard (when required) | `python3 packs/pack-specialty/skills/pdf-report-writing/scripts/validate_pdf.py report.pdf --ua` (runs veraPDF, PDF/UA-1 profile) | Machine-checkable Matterhorn failure conditions |
| 3. Layout | `python3 packs/pack-specialty/skills/pdf-report-writing/scripts/check_layout.py report.pdf`, then open every preview PNG | Clipped tables/figures, orphan headings, blank pages, mixed page sizes, font fallback boxes |
| 4. Manual review | A person, or the agent reading the PDF text and previews | Alt text that states the point, reading order, complex table headers, numbers matching across sections, links working |
| 5. Screen-reader spot check (public or regulated documents) | NVDA + a PDF reader, or the platform's screen reader | Real-world reading experience |

Tools only verify what machines can verify. Report results as "automated checks passed; manual checks done: ..."; never claim full compliance from tools alone.

## 5. Typical Fixes

| Symptom | Fix |
|---|---|
| `Tagged: no` | Typst older than 0.14 -> upgrade; WeasyPrint without `pdf/ua-1`; Chromium without `tagged=True` |
| Font `emb: no` | Install or ship the font file and point the engine to it; avoid base-14 PDF fonts |
| Boxes instead of Vietnamese letters | Font lacks glyphs: use Noto Sans or the brand font's Vietnamese subset |
| Title shows filename | Set the document title in the source |
| Table split without header | Typst `table.header`; CSS `thead { display: table-header-group; }` |
| Blank page in the middle | Remove forced breaks before already-breaking headings; `pagebreak(weak: true)` in Typst |
| Huge file | Charts as SVG not PNG screenshots; downsample photos to 300 dpi; subset fonts (engines do by default) |
| veraPDF "Figure without alternate text" | Add alt text, or mark the image decorative |

## 6. Installing Tools (ask the user first)

- Typst: official release binary or the system package manager.
- poppler-utils (`pdfinfo`, `pdffonts`, `pdftotext`, `pdftoppm`): system package manager.
- veraPDF: official installer from verapdf.org (Java).
- WeasyPrint / Playwright: inside the project's virtual environment, never globally.
