// Professional report template for Typst 0.14+.
// Build:   typst compile report.typ report.pdf                 (tagged PDF by default)
//          typst compile --pdf-standard ua-1 report.typ report.pdf   (PDF/UA-1)
// Replace every value in "Report settings" and every [bracketed] placeholder.

// ---- Report settings --------------------------------------------------------
#let report-title = "Water access review 2026"
#let report-subtitle = "Findings and recommendations"
#let report-author = "Analytics team"
#let report-org = "Example Organisation"
#let report-version = "1.0"
#let report-date = datetime(year: 2026, month: 12, day: 1)
#let report-lang = "en"   // "vi" for Vietnamese: keep a font that covers Vietnamese

// ---- Document and type ------------------------------------------------------
#set document(title: report-title, author: report-author, date: report-date)
#set text(font: ("Noto Sans", "Arial"), size: 12pt, lang: report-lang)
#set par(justify: false, leading: 0.75em, spacing: 1.3em)
#set page(paper: "a4", margin: 2.5cm)
#set heading(numbering: "1.1")
#show heading: set block(above: 1.6em, below: 0.8em)
#show heading.where(level: 1): set text(size: 20pt)
#show heading.where(level: 2): set text(size: 16pt)
#show heading.where(level: 3): set text(size: 13pt)
#show heading.where(level: 1): it => { pagebreak(weak: true); it }
#show figure.where(kind: table): set figure.caption(position: top)
#show link: underline

// A short source/notes line under a figure or table.
#let source(body) = block(above: 0.5em, text(size: 10pt)[Source: #body])

// ---- Cover (no page number) -------------------------------------------------
#page(numbering: none)[
  #v(30%)
  #text(size: 28pt, weight: "bold", report-title)
  #v(0.5em)
  #text(size: 16pt, report-subtitle)
  #v(2em)
  #report-org \
  #report-author \
  Version #report-version, #report-date.display("[day] [month repr:long] [year]")
]

// ---- Front matter (i, ii, iii) ----------------------------------------------
#set page(numbering: "i")
#counter(page).update(1)

#heading(numbering: none)[Executive summary]
// Write this LAST. Conclusion first, key numbers, ranked actions; about 5–10% of the report.
[Main conclusion in one or two sentences, with the key number.]

[Three to five key findings, each with a number.]

+ [Recommendation 1: what, who, by when.]
+ [Recommendation 2.]

#outline(title: [Contents], depth: 2)
#outline(title: [Tables], target: figure.where(kind: table))
// Add when the report has charts:
// #outline(title: [Figures], target: figure.where(kind: image))

// ---- Body (1, 2, 3) ---------------------------------------------------------
#set page(numbering: "1")
#counter(page).update(1)

= Introduction
[Purpose, scope, questions this report answers, intended reader.]

= Method
[Data sources, period, sample, limits. Enough detail to repeat the work.]

= Findings
@tab-access shows that rural access still trails urban access by 20 percentage points.

#figure(
  table(
    columns: (1fr, auto, auto),
    align: (left, right, right),
    stroke: (x: none, y: 0.5pt),
    table.header([*Area*], [*2025 (%)*], [*2026 (%)*]),
    [Urban], [92], [94],
    [Rural], [71], [74],
  ),
  caption: [Rural access to clean water still trails urban access by 20 points],
) <tab-access>
#source[National Household Survey 2026 (n = 12,400).]

// Chart pattern: vector image, action title, alt text stating the conclusion.
// #figure(
//   image("charts/access-trend.svg", alt: "Line chart: rural access rose from 61% in 2020 to 74% in 2026; urban stayed between 92% and 94%."),
//   caption: [Rural access has risen 13 points since 2020 but the gap persists],
// ) <fig-trend>
// #source[National Household Survey 2020–2026.]

= Discussion
[What the findings mean, why, and how certain they are.]

= Conclusions
[Answers to the questions in the introduction. No new data.]

= Recommendations
+ [Action, owner, deadline, expected effect. Traces to a finding.]

// ---- Back matter ------------------------------------------------------------
#heading(numbering: none)[References]
// #bibliography("refs.bib", style: "apa")
[References here, or the bibliography call above.]

#counter(heading).update(0)
#set heading(numbering: "A.1")
= Survey instrument
[Appendix content.]
