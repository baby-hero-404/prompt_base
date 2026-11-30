# Charts & Tables

Sources: World Bank "The Road to Results" ch. 13 (Presenting Results), Financial Times Visual Vocabulary, Knaflic "Storytelling with Data", Australian Government Style Manual (tables, figures), WCAG 2.2.

## 1. Table or Chart?

| Reader needs | Use |
|---|---|
| Exact values to look up or compare precisely | Table |
| A pattern: trend, ranking, gap, share, relationship | Chart |
| One or two numbers | A sentence ("74% of rural households...") |
| Hundreds of rows | Summary table in the body, full table in an appendix |

## 2. Choosing a Chart

| Relationship | Chart | Avoid |
|---|---|---|
| Change over time | Line (few series); column for few periods | Area charts with many stacked series |
| Ranking / comparison across categories | Horizontal bar, sorted | Unsorted bars; pie with more than 3 slices |
| Part of a whole | Stacked bar (100%), or a single highlighted bar | Pie or donut with many slices; 3D anything |
| Deviation from a target or average | Diverging bar | Two separate charts |
| Distribution | Histogram, box plot | Mean alone without spread |
| Correlation | Scatter plot (label notable points) | Dual-axis charts (they imply links that may not exist) |
| Geography | Choropleth with a sequential palette, plus a ranked bar for exact values | Maps for non-spatial questions |

Bars start at zero. Keep one scale per chart; small multiples beat crowded charts.

## 3. Anatomy of a Good Figure

```
Figure 4. Rural access to clean water still trails urban access by 20 points   <- action title (the conclusion)
Share of households with access to clean water, %, 2020–2026                   <- subtitle: measure, unit, period
[chart: direct labels on the lines, one highlight colour, grey for context, light or no gridlines]
Source: National Household Survey 2026 (n = 12,400). Note: 2023 survey not run.  <- source and notes below
```

- **Action title** states the finding; the subtitle states what is measured and in which unit.
- **Direct labels** on lines and bars instead of a legend where possible.
- **One accent colour** for the series that matters; others in neutral grey.
- Remove chartjunk: 3D, shadows, heavy gridlines, borders, redundant tick labels, decorative icons.
- Number formats match the text (same rounding and units).
- Export as **vector** (SVG or PDF); raster only for photos, at 300 dpi.
- Every figure is numbered, placed after its first mention, and referenced in the text ("Figure 4 shows...").
- Order of notes below a figure or table: abbreviations, specific notes, general notes, source.

## 4. Alt Text for Charts

- Say what the chart shows and its conclusion, not "a chart": "Line chart: rural access rose from 61% in 2020 to 74% in 2026; urban stayed between 92% and 94%."
- Keep it to one or two sentences; if the data matters in detail, provide the table (in an appendix or next to the chart).
- Purely decorative images are marked as artifacts (no alt text).
- In Typst: `image("trend.svg", alt: "...")`; in HTML: `<img alt="...">` or `<figure>` with `<figcaption>`.

## 5. Tables

- Use a table only for real rows and columns of data, never for layout.
- Header row (and header column when rows have labels) marked as headers: Typst `table.header(...)`, HTML `<th scope="col">`.
- No nested tables, no merged cells in data areas (they break screen readers); split complex tables.
- Order rows meaningfully (by size, time or geography), not the order the software produced.
- Units in the column header ("Revenue (USD m)"), not repeated in every cell.
- Right-align numbers with the same decimals; left-align text.
- Empty cells are explicit: `0`, `–` with a note, or `n/a`; never blank.
- Light horizontal rules only; highlight a total or key row sparingly.
- Caption **above** tables, below figures (common convention; be consistent).
- Long tables repeat the header row on each page; move very long tables to an appendix.

## 6. Colour for Data

- Categorical: up to about 6 distinguishable colours that also work for colour-blind readers (for example the Okabe–Ito palette); more categories means grouping or small multiples.
- Sequential (low to high): one hue light to dark. Diverging (below/above a midpoint): two hues with a neutral middle.
- Contrast of lines and markers against the background at least 3:1.
- Never rely on red/green alone; add labels, markers or patterns.
