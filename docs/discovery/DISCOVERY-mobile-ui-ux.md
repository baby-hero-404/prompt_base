# Discovery Report: Mobile UI/UX, PWA Layout & Audit Suite

## 1. TL;DR

`prompt_base` already has two strong foundations: [`skills/ux-ui-pro-max/`](../../skills/ux-ui-pro-max/SKILL.md) (design system search database, Three Dials, anti-AI-slop rules, and 8 craft rule files) and [`skills/mobile-design/`](../../skills/mobile-design/SKILL.md) (native iOS/Android, React Native, Flutter, touch psychology, and mobile navigation).

After cloning and inspecting the 5 repositories from the user's brief locally under `references/`, the main gaps are:
1. **Mobile Web & PWA Layout**: `mobile-design` focuses only on native/cross-platform apps (`React Native, Flutter, or native`), leaving a gap for responsive mobile web and PWAs (dynamic viewport `100dvh`, `env(safe-area-inset-*)`, virtual keyboard handling, touch vs pointer media queries, bottom tab bar/sheet on web, overscroll/pull-to-refresh control, offline/install UX).
2. **UI/UX Audit Workflow**: `ux-ui-pro-max` has a pre-flight checklist for new builds, but lacks a structured **UI/UX Audit** workflow (`file:line` severity reporting, responsive breakpoint checks across `390px`/`768px`/`1024px`/`1440px`, touch/a11y/form/consistency review) modeled on Vercel's Web Design Guidelines.
3. **7-Step End-to-End Workflow & Frontend Two-Pass Discipline**: Bridging Research & Design Direction, Information Architecture, Wireframe & User Flow, Visual Design, Responsive/Mobile Layout, Implementation, and UI/UX Audit, plus Anthropic `frontend-design`'s two-pass brainstorm + token/wireframe check and UX copy rules.
4. **Edu PWA Pattern Pack**: Dedicated mobile-first patterns for educational PWAs (lesson player, quiz/practice flow, streak/progress dashboard, offline download/sync banner).

**Recommendation:** Enhance `mobile-design` and `ux-ui-pro-max` in place (zero new overlapping skills), keeping both `SKILL.md` bodies concise (<=150 lines) and placing deep detail into topic-focused reference files.

---

## 2. Sources Analyzed (Local Clones)

Pinned commits and licenses (recorded 2026-12-01). Rules were re-expressed in our own words; no upstream text is copied.

| Source | Commit | License |
|---|---|---|
| `ui-ux-pro-max-skill` | `8dcc92c` (2026-11-30) | MIT |
| `anthropics-skills` | `e4bb5d9` (2026-11-16) | Apache-2.0 (per-skill `LICENSE.txt`) |
| `agent-skills` (Vercel) | `1a2c79d` (2026-10-27) | MIT |
| `taste-skill` | `952435f` (2026-11-27) | MIT |
| `designed-by-ai-skills` | `03c20ae` (2026-10-05) | MIT |


| Source | Tier | Local Clone | Verified Content |
|---|---|---|---|
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Community skill | `references/ui-ux-pro-max-skill/` | Inspected `src/ui-ux-pro-max/data/app-interface.csv` (32 mobile/RN accessibility, touch, navigation, form, and safe-area rules) and stack CSVs |
| [anthropics/skills (`frontend-design`)](https://github.com/anthropics/skills/tree/main/skills/frontend-design) | First-party (Anthropic) | `references/anthropics-skills/skills/frontend-design/SKILL.md` | Two-pass design plan (4-6 named hex tokens, type roles, ASCII wireframe + alignment), AI-tell calibration, UX copywriting rules (active voice, consistent CTA-to-toast labels, non-apologetic errors) |
| [vercel-labs/agent-skills (`web-design-guidelines`, `react-native-skills`)](https://github.com/vercel-labs/agent-skills) | Community skill | `references/agent-skills/skills/web-design-guidelines/SKILL.md`, `references/agent-skills/skills/react-native-skills/SKILL.md` | `web-design-guidelines` `file:line` UI/UX audit pattern; `react-native-skills` priority rules (FlashList, `Gesture.Tap`, `expo-image`, native navigators, safe-area scroll, `Pressable`) |
| [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | Community skill | `references/taste-skill/README.md`, `references/taste-skill/skills/taste-skill/SKILL.md` | Multi-viewport checks (`1440`, `1024`, `768`, `390`), empty ground checks, equal content edges, plain copy rules |
| [designed-by-ai/skills (`design-mobile-apps`)](https://github.com/designed-by-ai/skills) | Community skill | `references/designed-by-ai-skills/skills/design-mobile-apps/{SKILL.md,designing.md,implementing.md}` | Commercial Sleek API skill (`SLEEK_API_KEY`). Extracted portable mobile patterns only: style-direction authoring, React Native flex-direction default (`column` vs web `row`), edge-to-edge safe-area inset ownership per screen/navigator, user vs full-height review framing |

*Note (R1/R3):* All external repositories were inspected as read-only reference data; no external scripts or install commands were executed, and no paid API dependencies (e.g., Sleek API) were introduced.

---

## 3. Comparison vs. Current Skills

| Capability | `ux-ui-pro-max` (Before) | `mobile-design` (Before) | After |
|---|---|---|---|
| Design intelligence DB & Three Dials | Complete | Not linked | Linked via 7-step workflow |
| Anti-AI-slop & Taste rules | Complete | Missing | Cross-referenced from `mobile-design` |
| Frontend two-pass brainstorm + UX copy rules | Partial | Missing | Added to `ux-ui-pro-max` workflow & craft guidance |
| Native mobile (iOS/Android/RN/Flutter) | Stack CSV only | Complete | Updated with modern RN defaults (`Pressable`, `FlashList`, `expo-image`, safe-area edge ownership) |
| Mobile Web & PWA layout | Minimal (`100dvh`, `<768px`) | Missing | New `mobile-web-and-pwa.md` reference |
| Mobile-first screen patterns & wireframes | Landing patterns only | Navigation tree only | New `mobile-screen-patterns.md` reference |
| Edu PWA patterns (lesson, quiz, progress, offline) | Missing | Missing | New `edu-pwa-patterns.md` reference + dial preset |
| Structured UI/UX Audit (`file:line` review) | Pre-flight only | Missing | New `ui-ux-audit.md` reference in `ux-ui-pro-max` |

---

## 4. Gap Analysis & Footguns Catalog

### Gaps Verified in Repo (at discovery time; all resolved by T2-T4 of `mobile-ui-ux-enhance`)
1. [`skills/mobile-design/SKILL.md`](../../skills/mobile-design/SKILL.md): Description only triggers on `React Native, Flutter, or native mobile apps`; no `Triggers on` clause; no `reviewed:` frontmatter; no coverage of Mobile Web, PWA, or Edu PWA; missing modern React Native rule links (`FlashList`, `Pressable`, `expo-image`, flex-direction column trap).
2. [`skills/ux-ui-pro-max/SKILL.md`](../../skills/ux-ui-pro-max/SKILL.md): No `Triggers on` clause; no `reviewed:` frontmatter; lacks a 7-step product workflow bridging web design + mobile layout + audit; lacks a dedicated UI/UX Audit checklist (`file:line` findings); `brief-and-dials.md` lacks an Edu PWA preset.
3. [`tests/skills/trigger_cases.json`](../../tests/skills/trigger_cases.json): Zero trigger test cases for both `ux-ui-pro-max` and `mobile-design`.

### Mobile & PWA UI/UX Footguns
- **Viewport height trap**: Using `100vh` instead of `100dvh` causes bottom CTAs/tab bars to hide behind mobile browser chrome.
- **Notch & home-indicator overlap**: Missing `viewport-fit=cover` + `env(safe-area-inset-bottom)` on sticky bottom navigation or sheets.
- **Sticky hover on touch devices**: Relying on `:hover` without `@media (hover: hover) and (pointer: fine)` causes stuck hover states on mobile tap.
- **Virtual keyboard occlusion**: Fixed bottom action bars overlapping focused form/quiz inputs without `interactive-widget=resizes-content` or `KeyboardAvoidingView` / `scrollIntoView`.
- **iOS auto-zoom on inputs**: Font size `< 16px` on `<input>`/`<textarea>` triggers involuntary viewport zoom on iOS Safari.
- **React Native Flex Direction trap**: Porting web `display: flex` (row default) into React Native (`column` default) without explicit `flexDirection: 'row'`.
- **Gesture-only critical actions**: Swipe-to-delete or pull gestures without an accessible button fallback (breaks WCAG 2.2 Pointer Gestures / Dragging Movements).
- **Offline illusion in PWAs**: Showing stale cached lessons or failing quiz submissions silently without queued sync state and retry recovery.

---

## 5. Target Architecture

```
skills/mobile-design/
├── SKILL.md                              (rewritten <=150 lines, Mobile Web/PWA + Native)
└── references/
    ├── (existing 17 references kept)
    ├── mobile-web-and-pwa.md             (NEW: viewport, safe-area, touch vs hover, keyboard, PWA offline/install)
    ├── mobile-screen-patterns.md         (NEW: mobile-first layouts, bottom nav/sheet, cards, lists, forms)
    └── edu-pwa-patterns.md               (NEW: Edu PWA lesson player, quiz engine, progress/streak, offline sync UI)

skills/ux-ui-pro-max/
├── SKILL.md                              (enhanced <=150 lines: 7-step workflow, two-pass plan, audit link)
└── references/
    ├── brief-and-dials.md                (updated: Edu PWA preset + two-pass design plan + copy rules)
    ├── ui-ux-audit.md                    (NEW: Web & Mobile UI/UX Audit checklist + file:line output format)
    └── (all existing assets/craft/scripts preserved)
```

---

## 6. Decisions (User-Confirmed)

| Topic | Decision | Rationale |
|---|---|---|
| Skill structure | Enhance existing `mobile-design` and `ux-ui-pro-max` in place | Avoids duplicate/colliding UI/UX skills in registry |
| Platform scope | Both Mobile Web / PWA and Native (React Native, Flutter, iOS, Android) | Matches Edu PWA stack plus native mobile apps |
| Inclusions | Mobile-first layout patterns, Web Design Guidelines UI/UX Audit, 7-step workflow, cloned repo analysis | Covers full lifecycle from research to audit |
| Edu PWA depth | Dedicated pattern & component guide (`edu-pwa-patterns.md`) + dial preset | Directly supports lesson player, quiz, progress, and offline sync UI |

