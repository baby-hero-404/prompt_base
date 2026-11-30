# Report Structure & Writing

Sources: IEEE ProComm "Write Effective Reports", Australian Government Style Manual (Reports), GOV.UK "Publishing accessible documents", Minto "The Pyramid Principle".

## 1. The Three Blocks

| Block | Parts (in order) | Page numbers |
|---|---|---|
| Front matter | Cover, title page (title, subtitle, author/organisation, date, version), executive summary, contents, list of figures/tables (long reports), glossary/acronyms | Lower-case roman (`i, ii, iii`); cover unnumbered |
| Body | Introduction, method, findings, discussion, conclusions, recommendations | Arabic from the first body page (`1, 2, 3`) |
| Back matter | References, appendices (A, B, C...), index (rare) | Continue arabic |

Formal reports use every part; short informal reports may drop the title page, contents and lists. Headings: at most three numbered levels (1, 1.1, 1.1.1); deeper structure means the section should be split.

## 2. Outlines by Report Type

| Type | Body outline | Reader's question |
|---|---|---|
| Technical / engineering | Introduction -> requirements or problem -> method/design -> results -> discussion (limits, risks) -> conclusions -> recommendations | Does it work and what should we build or change? |
| Business case / proposal | Situation -> problem/opportunity -> options compared (cost, benefit, risk) -> recommended option -> implementation plan -> financials | Which option, at what cost, by when? |
| Research / evaluation | Background -> questions -> method and data -> findings per question -> discussion -> conclusions -> recommendations | What did we learn and how sure are we? |
| Audit / compliance | Scope and criteria -> method -> findings (each: condition, criterion, cause, effect, rating) -> recommendations with owners -> management response | What is wrong, how serious, who fixes it? |
| Status / progress | Summary (on track / at risk) -> progress vs plan -> metrics -> risks and issues -> decisions needed -> next period | Are we on track and what do you need from me? |

## 3. Executive Summary

- Written **last**, read first. Stands alone: a reader who stops here can decide.
- About 5–10% of the report (one page for most reports; never more than two).
- Order (conclusion first): purpose in one sentence -> main conclusion -> 3–5 key findings with numbers -> recommendations ranked, each with owner and timing -> scope and method in one or two sentences.
- No new information, no references to "Section 4 discusses...", no copied introduction.

| Bad | Good |
|---|---|
| "This report examines water access. Section 2 presents the method. Section 3 presents findings." | "Rural households still trail urban ones by 20 points in clean-water access (74% vs 94%). Extending the subsidy to the 12 lowest-coverage districts would close half the gap by 2028 at USD 4.1 million." |

## 4. Findings, Discussion, Recommendations

- **Findings**: what the data shows, neutral, each supported by a numbered figure or table that the text names ("Table 3 shows...").
- **Discussion**: what it means, why, limits of the data, alternative explanations.
- **Conclusions**: answers to the questions in the introduction; no new data.
- **Recommendations**: numbered, actionable, each traceable to a finding: *what* to do, *who* owns it, *by when*, expected effect. Rank by impact.

## 5. Style

- Plain language: sentences of about 25 words or fewer, one idea per paragraph, active voice ("The team tested..." not "Tests were carried out...").
- Topic sentence first in each paragraph; the rest supports it.
- Numbers: same unit and precision throughout; thousands separators; state the base for percentages ("74% of 2,300 households").
- Define each acronym on first use; add a glossary when there are more than about five.
- Sentence case for headings and captions; no ALL CAPS paragraphs.
- Hedge only where the evidence is uncertain, and say why.
- Vietnamese or other non-English reports: keep diacritics in the source (UTF-8) and choose fonts that cover them (see the typography reference in this folder).

## 6. Citations and Appendices

- One citation style throughout (APA, IEEE or Chicago author-date); in Typst, `bibliography("refs.bib", style: "apa")`, or the engine's equivalent.
- Cite data sources under every figure and table, not only in the reference list.
- Appendices hold detail that supports but would interrupt the body: full tables, survey instruments, derivations, raw data descriptions. Each appendix is referenced from the body.

## 7. Versions

- Title page or footer carries version and date; a short change log for revised editions.
- Mark drafts visibly ("Draft – not for distribution") and remove the mark for the final.
