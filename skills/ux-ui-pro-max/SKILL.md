---
name: ux-ui-pro-max
description: "Use when generating UI/UX designs, choosing color palettes, typography, or building modern responsive web components."
---

# UX/UI Pro Max - Design Intelligence

Design guide for web and mobile UI: 50+ styles, 97 palettes, 57 font pairings, 99 UX guidelines, 25 chart types across 9 stacks, a searchable database, and anti-AI-slop craft rules.

Apply when designing components or pages, choosing palettes and type, building landing pages or dashboards, reviewing UX, meeting accessibility requirements, or redesigning an existing UI.

---

## 0. Brief Inference (before any code)

Most bad design output comes from jumping to a default aesthetic. Read the room first.

1. **Signals**: page kind, vibe words, reference links/screenshots, audience, existing brand assets, quiet constraints (accessibility-first, public sector, regulated, children). Constraints override taste; for redesigns, existing assets are the starting material.
2. **State a one-line Design Read**: **"Reading this as: \<page kind\> for \<audience\>, with a \<vibe\> language, leaning toward \<design system or aesthetic family\>."**
3. **Ambiguous brief**: ask exactly **one** question, only when the read genuinely diverges. If you can infer confidently, declare the read and proceed.

Examples and the full signal list: `references/brief-and-dials.md`.

---

## 1. Three Dials

Set after the design read; every layout, motion and density decision follows them.

* **`DESIGN_VARIANCE`** - 1 = perfect symmetry, 10 = artsy chaos
* **`MOTION_INTENSITY`** - 1 = static, 10 = cinematic / physics
* **`VISUAL_DENSITY`** - 1 = art gallery / airy, 10 = cockpit / packed data

**Baseline:** `8 / 6 / 4` unless the design read overrides it.

| Signal | VARIANCE | MOTION | DENSITY |
|---|---|---|---|
| "minimalist / clean / calm / editorial / Linear-style" | 5-6 | 3-4 | 2-3 |
| "premium consumer / Apple-y / luxury / brand" | 7-8 | 5-7 | 3-4 |
| "playful / wild / Dribbble / Awwwards / experimental" | 9-10 | 8-10 | 3-4 |
| "landing page / portfolio / marketing site (default)" | 7-9 | 6-8 | 3-5 |
| "trust-first / public-sector / regulated / a11y-critical" | 3-4 | 2-3 | 4-5 |
| "dashboard / data-heavy / analytics" | 3-5 | 3-4 | 7-9 |
| "redesign - preserve" | match existing | +1 | match existing |
| "redesign - overhaul" | +2 | +2 | match existing |

Use-case presets and what each dial level means in layout, motion and spacing: `references/brief-and-dials.md`.

---

## 2. Rule Categories & Craft Reference

| Priority | Category | Critical Checks | Reference Doc |
|---|---|---|---|
| 1 | **Accessibility (CRITICAL)** | 4.5:1 text contrast (3:1 large), visible focus rings, aria-labels on icon buttons, honor `prefers-reduced-motion` | [Accessibility Baseline](references/craft/accessibility-baseline.md) |
| 2 | **Touch & Interaction (CRITICAL)** | 44x44px min target size, `cursor-pointer` on clickables, single line desktop CTA, clear error feedback | [Form Validation](references/craft/form-validation.md) |
| 3 | **Performance (HIGH)** | Animate transform/opacity ONLY, LCP < 2.5s, reserve layout space (CLS < 0.1), WebP/lazy images | [Quick Reference](references/quick-reference.md) |
| 4 | **Layout & Responsive (HIGH)** | `min-h-[100dvh]` over `h-screen`, CSS Grid over calc math, declare <768px fallback explicitly | [Quick Reference](references/quick-reference.md) |
| 5 | **Typography & Color (HIGH)** | Max 2 typefaces, positive tracking on ALL CAPS, negative tracking on display (>=32px), 60-30-10 palette | [Typography](references/craft/typography.md), [Color](references/craft/color.md) |
| 6 | **Animation (MEDIUM)** | 150-300ms micro-interactions, motivated motion only, max 1 marquee, reduced-motion fallback | [Animation Discipline](references/craft/animation-discipline.md) |
| 7 | **Style Selection (MEDIUM)** | Standard SVG icon library (Phosphor, Radix, Tabler), never emojis or hand-rolled SVG paths | [Pattern Vocabulary](references/pattern-vocabulary.md) |
| 8 | **Charts & Data (LOW)** | Accessible palettes, provide semantic table alternative for screen readers | [Extended Reference](references/extended-reference.md) |

---

## 3. Five Required States

Every surface that fetches, transforms or accepts data renders all five. Shipping only "populated" is the #1 AI design failure.

| State | Triggered when | Must contain |
|---|---|---|
| **Loading** | Data is in flight | Skeleton/spinner + 15s "taking longer" fallback |
| **Empty** | No records yet | Headline, explanation, primary CTA |
| **Error** | Fetch/validation failed | Plain-language cause, recovery action, preserved input |
| **Populated** | Data present | The primary design |
| **Edge** | Extreme volume, long strings, missing fields | Layout that does not break |

---

## 4. Anti-AI Defaults: the 7 Cardinal Sins (P0 - must fix)

1. **AI-purple/indigo accent** (`#6366f1`, `#4f46e5`, `#4338ca`, `#8b5cf6`, `#7c3aed`, `#a855f7`) unless the brief names it as the brand colour.
2. **Two-stop "trust" gradient hero** (purple-blue, blue-cyan, indigo-pink). A flat surface + intentional type wins.
3. **Emoji as feature icons** in headings, buttons or lists. Use 1.6-1.8px stroke monoline SVG.
4. **Inter/system-ui as display font.** Use the design system's display font; otherwise Geist, Outfit, Cabinet Grotesk or Satoshi.
5. **Rounded card with a coloured left-border accent** (the "AI dashboard tile"). Drop the radius or the border.
6. **Invented metrics** ("10x faster", "99.9% uptime"). Real data or labelled placeholders.
7. **Filler copy** ("Lorem ipsum", "Feature one/two/three"). Design around realistic content.

Layout tells (3 equal cards, centered hero at high variance, startup-slop names, fake screenshots): `references/brief-and-dials.md`; full P1/P2 tells and the soul guide: `references/craft/anti-ai-slop.md`.

---

## 5. Load on Demand

| Task | Load |
|---|---|
| Choosing a design system, redesigning a page, using the search tool, pre-flight checklist before delivery | `references/design-system-and-checklist.md` |
| Search tool usage, stack guidelines, example workflows | `references/extended-reference.md` |
| Named UI patterns (50+) | `references/pattern-vocabulary.md` |
| Craft rules: typography, colour, animation, states, accessibility, laws of UX | `references/craft/` (one file per topic) |
| Presets, dial scale, design-read examples, layout tells | `references/brief-and-dials.md` |

Pre-flight: if one box in the checklist cannot be honestly ticked, the page is not done.
