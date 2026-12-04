---
name: ux-ui-pro-max
description: "Use when generating UI/UX designs, choosing color palettes, typography, building modern responsive web components, auditing UI/UX source code, or writing prompts for Stitch. Triggers on ui ux, ui design, ux audit, web design guidelines, color palette, design system, frontend design, stitch, stitch prompt, design prompt."
reviewed: 2026-12-01
---

# UX/UI Pro Max - Design Intelligence

Design guide for web, PWA, and mobile UI: searchable design database (styles, palettes, fonts, UX guidelines, charts, stacks), Three Dials, two-pass design planning, anti-AI-slop craft rules, and UI/UX audit.

---

## 0. Brief Inference & Two-Pass Plan (before any code)

1. **Read the room:** Infer page kind, vibe, audience, existing brand assets, and quiet constraints (accessibility-first, public sector, education, children). Constraints override taste.
2. **Design Read:** State one line: **"Reading this as: `<page kind>` for `<audience>`, with a `<vibe>` language, leaning toward `<system or aesthetic>`."**
3. **Two-Pass Plan:** Draft 4–6 named hex tokens, 1–2 typefaces, an ASCII wireframe (desktop + mobile), and 1–2 product principles; self-critique against generic defaults before coding (`references/brief-and-dials.md`). Ask **one** question only if the read genuinely diverges.

---

## 1. Three Dials

Set after the design read (`DESIGN_VARIANCE` symmetry-to-editorial, `MOTION_INTENSITY` static-to-physics, `VISUAL_DENSITY` airy-to-cockpit). **Baseline:** `8 / 6 / 4`.

| Signal | VARIANCE | MOTION | DENSITY |
|---|---|---|---|
| "minimalist / clean / calm / editorial / Linear-style" | 5-6 | 3-4 | 2-3 |
| "premium consumer / Apple-y / luxury / brand" | 7-8 | 5-7 | 3-4 |
| "playful / wild / Dribbble / Awwwards / experimental" | 9-10 | 8-10 | 3-4 |
| "landing page / portfolio / marketing site (default)" | 7-9 | 6-8 | 3-5 |
| "trust-first / public-sector / regulated / a11y-critical" | 3-4 | 2-3 | 4-5 |
| "dashboard / data-heavy / analytics" | 3-5 | 3-4 | 7-9 |
| "edu pwa / mobile learning / mobile app" | 5-6 | 4-5 | 5 |

---

## 2. Seven-Step Product UI/UX Workflow

| Step | Focus | Tool / Skill Reference |
|---|---|---|
| 1. Research & Design Direction | Design Read, Dials, `--design-system` search | `references/design-system-and-checklist.md` |
| 2. Information Architecture | Nav hierarchy, routes, 3–5 primary tabs/links, clear back/breadcrumb affordances | `references/brief-and-dials.md` <!-- contract:ignore -->(optional when `pack-mobile` is installed: `mobile-design` skill `packs/pack-mobile/skills/mobile-design/references/mobile-navigation.md`)<!-- /contract:ignore --> |
| 3. Wireframe & User Flow | ASCII wireframes, 5 required states, copy verbs | `references/brief-and-dials.md`, `references/craft/state-coverage.md` |
| 4. Visual Design | Tokens, typography, 60-30-10 color, anti-slop | `references/craft/typography.md`, `references/craft/color.md` |
| 5. Responsive / Mobile Layout | `min-h-[100dvh]`, `env(safe-area-inset-*)`, `>=44x44px` touch targets, `<768px` collapse | `references/quick-reference.md` <!-- contract:ignore -->(optional when `pack-mobile` is installed: `mobile-design` skill `packs/pack-mobile/skills/mobile-design/references/mobile-web-and-pwa.md`)<!-- /contract:ignore --> |
| 6. Implementation | `--stack <name>` rules, forms, reduced motion | `references/extended-reference.md`, `references/craft/` |
| 7. UI/UX Audit | `file:line` compliance & multi-viewport audit | `references/ui-ux-audit.md` (source `file:line`), `references/design-system-and-checklist.md`; for a running app use the `webapp-audit` skill |

---

## 3. Five Required States & Craft Priorities

Every data-driven surface renders all five states: **Loading** (skeleton + 15s fallback), **Empty** (headline + explanation + CTA), **Error** (cause + recovery + preserved input), **Populated**, and **Edge** (extreme volume, long text, offline).

| Priority | Category | Critical Checks | Reference Doc |
|---|---|---|---|
| 1 | **Accessibility (CRITICAL)** | 4.5:1 text (3:1 large), focus rings, aria-labels, `prefers-reduced-motion` | `references/craft/accessibility-baseline.md` |
| 2 | **Touch & Interaction (CRITICAL)** | `>=44x44px` target, `cursor-pointer`, hover gated, clear error copy | `references/craft/form-validation.md` |
| 3 | **Performance & Layout (HIGH)** | `transform`/`opacity` only, `min-h-[100dvh]`, `CLS < 0.1`, `<768px` collapse | `references/quick-reference.md` |
| 4 | **Typography & Color (HIGH)** | Max 2 typefaces, tracking discipline, 60-30-10 palette | `references/craft/typography.md`, `references/craft/color.md` |
| 5 | **Motion & Vocabulary (MEDIUM)** | 150–300ms micro-interactions, standard SVG icons | `references/craft/animation-discipline.md`, `references/pattern-vocabulary.md` |

---

## 4. Anti-AI Defaults: the 7 Cardinal Sins (P0)

1. **AI-purple/indigo accent** (`#6366f1`–`#a855f7`) unless named as brand color.
2. **Two-stop "trust" gradient hero** (purple-blue, blue-cyan, indigo-pink).
3. **Emoji as feature icons** (`✨`, `🚀`, `🎯`); use 1.6–1.8px stroke monoline SVG.
4. **Inter/`system-ui` as display font** when design system sets a distinct display face.
5. **Rounded card with colored left-border accent** ("AI dashboard tile").
6. **Invented metrics** (`"10x faster"`, `"99.9% uptime"`) or **filler copy** (`"Lorem ipsum"`).
7. **Template chrome:** ALL-CAPS eyebrow labels on every heading, `'WORD — fragment'`, or `'→'` on every link.

---

## 5. Load on Demand

| Task | Load |
|---|---|
| UI/UX Audit (`file:line` review for web, PWA, mobile) | `references/ui-ux-audit.md` |
| Design system selection, redesign protocol, CLI search, pre-flight | `references/design-system-and-checklist.md` |
| Search tool usage, stack guidelines, example workflows | `references/extended-reference.md` |
| Named UI patterns (50+) & craft rules | `references/pattern-vocabulary.md`, `references/craft/` |
| Presets, dial scale, two-pass plan, UX copy rules | `references/brief-and-dials.md` |
| Copy-ready Stitch UI prompts (7-phase flow) | `references/stitch-prompts.md` |
| Mobile-first, PWA, Edu PWA, React Native, Flutter layouts | Local responsive checks (`min-h-[100dvh]`, `>=44px` targets, safe areas) <!-- contract:ignore -->; optional when `pack-mobile` is installed: `mobile-design` skill<!-- /contract:ignore --> |
