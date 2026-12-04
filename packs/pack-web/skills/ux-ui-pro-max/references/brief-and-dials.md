# Brief Inference & Dials: Detail

Detail moved out of `SKILL.md` (sections 0, 1 and 4). The rules there stay authoritative; this file holds examples, presets and the full dial scale.

## Example design reads

- *"Reading this as: B2B SaaS landing for technical buyers, with a Linear-style minimalist language, leaning toward Tailwind utilities + Geist + restrained motion."*
- *"Reading this as: solo designer portfolio for hiring managers, with an editorial / kinetic-type language, leaning toward native CSS + scroll-driven animation + custom typography."*

## Signals in more detail

1. **Page kind**: landing (SaaS / consumer / agency / event), portfolio (dev / designer / studio), redesign (preserve vs overhaul), editorial / blog, dashboard, mobile app.
2. **Vibe words**: "minimalist", "calm", "Linear-style", "Awwwards", "brutalist", "premium consumer", "Apple-y", "playful", "serious B2B", "editorial", "agency-y", "glassy", "dark tech".
3. **Reference signals**: URLs linked, screenshots pasted, products named, competing brands.
4. **Audience**: B2B procurement panel vs design-conscious consumer vs recruiter scanning a portfolio. The audience picks the aesthetic, not your taste.
5. **Existing brand assets**: logo, colour, type, photography. For redesigns these are starting material, not optional input.
6. **Quiet constraints**: accessibility-first audiences, public sector, regulated industries, trust-first commerce, children's products. These override aesthetic preference.

## Use-case presets

| Use case | VARIANCE | MOTION | DENSITY |
|---|---|---|---|
| Landing (SaaS, mainstream) | 7 | 6 | 4 |
| Landing (Agency / creative) | 9 | 8 | 3 |
| Landing (Premium consumer) | 7 | 6 | 3 |
| Portfolio (Designer / studio) | 8 | 7 | 3 |
| Portfolio (Developer) | 6 | 5 | 4 |
| Dashboard (Analytics / Admin) | 4 | 3 | 8 |
| Editorial / Blog | 6 | 4 | 3 |
| Public-sector service | 3 | 2 | 5 |
| Mobile app | 6 | 5 | 5 |
| Edu PWA / Learning app | 5 | 4 | 5 |

## Two-Pass Design Plan (before writing code)

1. **Pass 1 — Compact spec:** State the Design Read, then draft:
   - **Palette:** 4–6 named hex tokens (background, surface, text, muted, primary accent, semantic status).
   - **Typography:** 1–2 typefaces with clear display/body roles and scale.
   - **Layout wireframe:** Short ASCII wireframe for desktop (`1440px`) and mobile (`390px`) with explicit alignment guidance.
   - **Principles:** 1–2 memorable product-specific choices.
2. **Pass 2 — Self-critique:** Check whether the draft looks like a generic template for any similar app. Strip template chrome (gratuitous ALL-CAPS eyebrow labels above every heading, `'WORD — fragment'` tags, `'→'` appended to every link, uniform rounded SaaS card grids, warm-cream `#F4F1EA` + terracotta `#D97757` defaults) before coding.

## UX Copywriting Discipline

- **Plain & active:** Write from the learner/user's viewpoint (`"Manage notifications"`, not `"Webhook config"`). Use specific action verbs (`"Save changes"`, not `"Submit"`).
- **Label continuity:** Keep the exact action verb across the flow (`"Publish"` button -> `"Published"` toast).
- **Errors & empty states:** State what failed and how to recover without apologizing; treat empty states as a clear invitation to act.

## How the dials drive output

- **DESIGN_VARIANCE:** `1-3` (symmetrical grids, equal padding) → `4-7` (offset overlaps, asymmetric) → `8-10` (masonry, huge empty zones).
- **MOTION_INTENSITY:** `1-3` (hover/active only) → `4-7` (CSS transitions, opacity+transform) → `8-10` (scroll reveals, parallax, physics).
- **VISUAL_DENSITY:** `1-3` (airy whitespace, py-32+) → `4-7` (standard web app spacing) → `8-10` (tight padding, 1px separators, font-mono).

## Production-test tells & adding soul

- **Avoid 3-column equal feature cards** when DESIGN_VARIANCE > 4 (prefer 2-column zig-zag, asymmetric grid, or horizontal scroll).
- **No centered hero** when DESIGN_VARIANCE > 4 (prefer split-screen or asymmetric).
- **No startup-slop names/verbs** (Acme, Elevate, Revolutionize) or generic placeholders (John Doe).
- **No div-based fake screenshots** (use real or generated images).
- Complete P1/P2 soft tells, token-leak audits and the 80/20 soul guide: `craft/anti-ai-slop.md` in this folder.
