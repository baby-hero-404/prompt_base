# Edu PWA Mobile Patterns & Components

> Mobile-first patterns for educational PWAs: focused study navigation, lesson players, interactive quizzes, progress tracking, and offline-first sync UX.

---

## 1. Edu PWA Information Architecture

- **Top-level navigation (4 tabs max):** `Learn` (Home / Active Path), `Courses` (Catalog / Modules), `Practice` (Review / Flashcards), `Progress` (Stats / Saved Offline).
- **Focus Mode rule:** Hide the bottom tab bar inside active Lesson Players and Quizzes so learners do not lose state from accidental tab taps, and free up vertical viewport height.
- **Resume-First Home:** Top viewport card highlights the learner's single active module (`"Resume Lesson 4: Fractions — 6 min left"`) with a thumb-reachable `"Continue"` CTA before browsing secondary courses.

---

## 2. Lesson & Media Player Layout

```
┌──────────────────────────────┐
│ [←] Lesson Title   [Offline] │  ← Compact top bar + download/bookmark toggle
├──────────────────────────────┤
│ Video / Diagram / Reading    │  ← 16:9 media frame (or scrollable reading canvas)
│ (sticky or collapsible)      │     Never trap page scroll; preserve aspect-ratio
├──────────────────────────────┤
│ Segmented Tabs:              │  ← Notes | Transcript | Resources (max 3 tabs)
│ Content / Key Takeaways      │
├──────────────────────────────┤
│ [Prev]   [Mark Complete / →] │  ← Sticky bottom bar + env(safe-area-inset-bottom)
└──────────────────────────────┘
```

- **Reading comfort:** Constrain prose width (`max-width: 65ch`), `16–18px` font size, `1.6` line height, and support light/dark + optional font-size toggle (`A-` / `A+`).
- **Audio/video ergonomics:** Large `>=48px` play/pause and `15s` seek targets; captions toggle visible; persist playback timestamp locally every few seconds so offline resume works seamlessly.

---

## 3. Interactive Quiz & Practice Flow

- **One question per screen (mobile):** Avoid long scrolling multi-question forms on phones. Show a thin top progress bar (`Question 3 of 8`) + Exit button with confirmation only if progress would be lost.
- **Full-row answer options:** Render choice cards as full-width buttons (`min-height: 52px`, `gap: 12px`, `border-radius` consistent with system), using radio/checkbox semantics + clear selected border + icon (never rely on color alone).
- **Bottom feedback drawer:**
  1. User selects option → Sticky bottom CTA activates (`"Check answer"`).
  2. On check → Slide up a compact bottom feedback banner (`Correct` / `Review why`) with brief 1–2 line explanation + `"Continue"` button in the exact same thumb position.
- **Keyboard & accessibility:** Support arrow keys / number keys (`1–4`) on tablet/desktop keyboards, announce feedback via `aria-live="polite"`, and never start punitive countdown timers unless explicitly requested for timed exams.

---

## 4. Progress, Streaks & Module Map

- **Readable hierarchy:** Show weekly goal / streak concisely in one compact header strip; avoid noisy gamification clutter (confetti on every tap, fake leaderboards).
- **Module status clarity:** Each lesson row uses distinct icon + label state:
  - `Completed` (check icon + muted/success tint)
  - `In Progress` (progress ring/bar + `"Resume"`)
  - `Available` (ready state)
  - `Locked` (lock icon + brief unlock requirement, e.g., `"Complete Lesson 2 first"`)
  - `Downloaded` (offline check badge when cached)
- **Milestones:** Celebrate module completion on a dedicated summary card showing accuracy, time spent, and next recommended action.

---

## 5. Offline Download & Sync UX (PWA Core)

| State | UI Representation | User Action |
|---|---|---|
| **Not downloaded** | Download icon + size (`"18 MB"`) | Tap to cache module assets (HTML/JSON/audio/video) via Cache Storage / IndexedDB |
| **Downloading** | Determinate progress ring (`45%`) + Cancel (`>=44px`) | Tap to pause/cancel cleanly |
| **Available offline** | Subtle `"Saved offline"` badge + Remove option in overflow menu | Launches identically offline without network errors |
| **Offline + queued changes** | Top/bottom status pill: `"Offline — 2 quiz attempts queued"` | Auto-syncs when `online` fires; provide manual `"Sync now"` when reconnected |
| **Sync error / storage full** | Clear cause (`"Device storage low — free 50 MB"`) + `"Manage downloads"` | Direct link to downloaded items cleanup screen |

