# Specifications: Mobile UI/UX & Audit Enhancement

## Deliverables Tree
```
docs/discovery/DISCOVERY-mobile-ui-ux.md
docs/openspecs/mobile-ui-ux-enhance/{proposal.md,specs.md,tasks.md}
scripts/clone_references.sh   (optional folder-name parameter only)
skills/mobile-design/
├── SKILL.md
└── references/
    ├── mobile-web-and-pwa.md
    ├── mobile-screen-patterns.md
    └── edu-pwa-patterns.md
skills/ux-ui-pro-max/
├── SKILL.md
└── references/
    ├── brief-and-dials.md
    └── ui-ux-audit.md
tests/skills/trigger_cases.json
README.md
registry.min.json
docs/ai/manifest.json
```
`ARCHITECTURE.md` is intentionally not in the tree: it is only touched if it lists these skills (check with `grep -n "mobile-design\|ux-ui-pro-max" ARCHITECTURE.md`).

## Functional Requirements
- **REQ-1 (Mobile Web & PWA Coverage):** `skills/mobile-design/references/mobile-web-and-pwa.md` documents viewport units (`100dvh`), safe-area insets (`env(safe-area-inset-*)`, `viewport-fit=cover`), virtual keyboard avoidance, touch-vs-hover media queries, iOS `16px` input rule, `overscroll-behavior`, and PWA install/offline/update UX patterns.
- **REQ-2 (Mobile-First Screen Patterns):** `skills/mobile-design/references/mobile-screen-patterns.md` documents mobile-first layout skeletons, bottom navigation, bottom sheets/drawers, sticky action bars, thumb-zone placement, and empty/loading/error mobile states.
- **REQ-3 (Edu PWA Pattern Pack):** `skills/mobile-design/references/edu-pwa-patterns.md` documents mobile-first educational PWA patterns: lesson/media player layout, interactive quiz & answer feedback flow, progress/streak/module map UI, and offline download & queued sync state indicators.
- **REQ-4 (7-Step Workflow & Two-Pass Design):** `skills/ux-ui-pro-max/SKILL.md` and `references/brief-and-dials.md` incorporate the 7-step UI/UX workflow (Research & Design Direction, Information Architecture, Wireframe & User Flow, Visual Design, Responsive / Mobile Layout, Implementation, UI/UX Audit), two-pass design plan (palette + type + ASCII wireframe + self-critique), UX microcopy discipline, and an Edu PWA dial preset.
- **REQ-5 (UI/UX Audit Mode):** `skills/ux-ui-pro-max/references/ui-ux-audit.md` provides a structured Web & Mobile UI/UX Audit checklist (accessibility, touch & mobile ergonomics, responsive viewports `390/768/1024/1440`, forms & validation, state coverage, visual/token consistency) and `file:line` finding format.
- **REQ-6 (Cross-Skill Handoff):** `ux-ui-pro-max` and `mobile-design` reference each other cleanly without circular bloat or invalid paths.

## Acceptance Criteria (verifiable)
| Req | Pass when | Check |
|---|---|---|
| REQ-1 | The reference file covers all 8 topics named in REQ-1 | `grep -c -i -E "100dvh|safe-area-inset|viewport-fit|interactive-widget|hover: hover|16px|overscroll-behavior|offline" skills/mobile-design/references/mobile-web-and-pwa.md` finds every term |
| REQ-1 | Browser-support caveats are stated: `interactive-widget` is Chromium-only (needs a `visualViewport`/`scrollIntoView` fallback for Safari); `100dvh` keeps a `100vh` fallback | manual read |
| REQ-2 | Covers bottom nav, bottom sheet, sticky action bar, thumb zone, and empty/loading/error states | manual read |
| REQ-3 | Covers lesson player, quiz feedback, progress/streak map, offline queue states | manual read |
| REQ-4 | `SKILL.md` lists all 7 steps in order; `brief-and-dials.md` has the Edu PWA preset | `grep -n -i "edu pwa" skills/ux-ui-pro-max/references/brief-and-dials.md` |
| REQ-5 | Audit output uses `file:line` and a severity per finding; checks `390/768/1024/1440` | `grep -n -E "390|768|1024|1440|file:line" skills/ux-ui-pro-max/references/ui-ux-audit.md` |
| REQ-6 | Each skill names the other once, with no circular loading instruction | `make skill-check` (contract tier) |

## Footgun Traceability
Each footgun in `DISCOVERY-mobile-ui-ux.md` section 4 must appear as a rule in `mobile-web-and-pwa.md`, `mobile-screen-patterns.md`, or the `mobile-design` NEVER list: viewport height, notch/home indicator, sticky hover, keyboard occlusion, iOS input zoom, RN flex-direction default, gesture-only actions, offline illusion.

## Provenance & Licensing
- External repos are read-only reference data (R1/R3). Rules are re-expressed in our own words; no verbatim copying of upstream text.
- Before release, record each source's license and the cloned commit SHA in the discovery doc, section 2.
- No paid API or network call is added (R4).

## Non-Functional & Quality Gate Requirements
- **NFR-1 (Lint Compliance):** Both `SKILL.md` files have valid YAML frontmatter, `Triggers on:` and `Use when` in `description`, `reviewed: 2026-12-01`, and body <= 150 lines (`make skill-check` passes with 0 errors and 0 warnings on modified skills).
- **NFR-2 (Contract Compliance):** All backticked paths and named `<skill-name> skill` references pass `scripts/skill_contract.py`.
- **NFR-3 (Trigger Precision & Recall):** Trigger keywords for `mobile-design` and `ux-ui-pro-max` do not collide with existing skills and achieve >= 90% precision/recall in `scripts/trigger_test.py`. Each skill has at least 3 positive cases and 1 negative case (a nearby prompt that must not trigger it, e.g. a pure backend or Flutter-game prompt).
- **NFR-4 (Full Verification):** `make registry` and `make verify` pass 100% after all edits.

