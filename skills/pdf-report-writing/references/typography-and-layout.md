# Typography & Page Layout

Sources: GOV.UK "Publishing accessible documents", DWP Accessibility Manual, ONS Service Manual (accessible text formatting), Australian Government Style Manual, WCAG 2.2.

## 1. Type

| Element | Rule |
|---|---|
| Body font | Clear sans-serif with full coverage of the report's language (Noto Sans, Source Sans 3, Inter, Arial). A serif body is acceptable for long printed reports if the brand requires it. |
| Body size | **12pt minimum**; 14pt when accessibility is a priority; 16pt+ for large-print editions |
| Line spacing | 1.3–1.5 × font size; paragraph spacing larger than line spacing |
| Line length | 60–80 characters (one column on A4/Letter with 2.5 cm margins at 12pt is about right) |
| Alignment | Left aligned, ragged right; **never justified** (uneven word gaps) |
| Emphasis | Bold, sparingly; no underline except links; no long italic or ALL CAPS passages |
| Headings | Clear size steps (for example 20 / 16 / 13pt), sentence case, kept with the next paragraph |
| Numbers in tables | Tabular (fixed-width) figures, right aligned |

Vietnamese and other diacritic-heavy languages: check that every glyph renders (no boxes) and that copied text keeps its accents. Noto Sans covers Vietnamese.

## 2. Colour and Contrast

- Text contrast at least 4.5:1; 3:1 for large text (18pt+, or 14pt bold) and for chart lines and markers (WCAG 2.2 AA).
- Dark grey or black on white for body text; no text over photos or busy backgrounds.
- Colour never carries meaning alone: pair it with labels, patterns or position.
- Check the palette in greyscale and with a colour-blindness simulator.

## 3. Page Setup

| Setting | Default |
|---|---|
| Paper | A4 (Letter for US readers); same size on every page |
| Margins | 2–2.5 cm; inner margin +0.5 cm if bound |
| Columns | One. Two columns break reading order and screen-reader flow. |
| Header | Short report title (and chapter in long reports); none on the cover |
| Footer | Page number; optional version/date and classification |
| Page numbers | Cover unnumbered; front matter `i, ii, iii`; body restarts at `1` |

## 4. Breaks and Flow

- Start each top-level section on a new page in long reports; never leave a heading as the last line of a page.
- Keep figures and short tables together; captions stay with their figure.
- Long tables may break across pages but repeat their header row.
- Avoid widows and orphans (single lines stranded at the top or bottom of a page).
- No intentionally blank pages in a PDF meant for screens.

## 5. Typst Page Setup (default engine)

```typst
#set document(title: "Water access review 2026", author: "Analytics team")
#set text(font: ("Noto Sans", "Arial"), size: 12pt, lang: "en")
#set par(justify: false, leading: 0.75em, spacing: 1.3em)
#set page(paper: "a4", margin: 2.5cm)
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => { pagebreak(weak: true); it }

#page(numbering: none)[ /* cover */ ]
#set page(numbering: "i")
#counter(page).update(1)
// executive summary, contents
#set page(numbering: "1")
#counter(page).update(1)
// body
```

Tables repeat their `table.header(...)` across pages by default. Wrap a short block in `#block(breakable: false)[...]` to keep it on one page. The full skeleton is the template in this skill's templates folder.

## 6. HTML/CSS Page Setup (WeasyPrint, Chromium)

```css
@page { size: A4; margin: 2.5cm;
        @bottom-center { content: counter(page); } }
@page :first { @bottom-center { content: none; } }
@page front { @bottom-center { content: counter(page, lower-roman); } }
.front-matter { page: front; }
.body-start { counter-reset: page 1; }
body { font: 12pt/1.45 "Noto Sans", Arial, sans-serif; text-align: left; }
h1 { break-before: page; }
h1, h2, h3 { break-after: avoid; }
figure, tr { break-inside: avoid; }
thead { display: table-header-group; }   /* repeat header rows */
p { orphans: 3; widows: 3; }
```

Margin boxes (`@bottom-center`) and named pages work in WeasyPrint. Chromium supports margin boxes from version 131; on older browsers use Playwright's `header_template` / `footer_template` (with `display_header_footer=True`). Render and look at the pages either way: CSS Paged Media support differs between engines.
