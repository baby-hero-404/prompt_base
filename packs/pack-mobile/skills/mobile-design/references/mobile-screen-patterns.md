# Mobile-First Screen & Layout Patterns

> Screen skeletons, thumb-zone ergonomics, navigation patterns, and responsive collapse rules across Mobile Web, PWA, and Native apps.

---

## 1. Ergonomic Zones (360–430px Width)

```
┌──────────────────────────────┐
│ Top App Bar (48-56px + top   │  ← Title, back, secondary utility (search/filter)
│ safe-area)                   │     Avoid placing primary CTAs here
├──────────────────────────────┤
│                              │
│ Scrollable Main Content      │  ← Single column by default; max 2 compact stat
│ (16px horizontal padding,    │     tiles per row; generous 44-48px row targets
│  12-16px vertical gap)       │
│                              │
├──────────────────────────────┤
│ Sticky Action Bar / FAB      │  ← Primary screen CTA (e.g., "Continue", "Check")
├──────────────────────────────┤
│ Bottom Tab Bar (3-5 items)   │  ← Top-level destinations only (hidden in focus flows)
│ + env(safe-area-inset-bottom)│
└──────────────────────────────┘
```

---

## 2. Navigation Pattern Rules

| Pattern | When to Use | Guardrails |
|---|---|---|
| **Bottom Tab Bar** | 3–5 peer top-level sections | Always render icon + short 1-word label; preserve scroll/stack per tab; hide during focused flows (checkout, quiz, onboarding) |
| **Responsive Rail / Sidebar** | Tablet (`>=768px`) & desktop (`>=1024px`) | Convert bottom bar into left navigation rail at `md:` and full sidebar at `lg:` so IA stays identical across breakpoints |
| **Sticky Top Bar** | Sub-screens, detail views | Back button `>=44x44px` hit target on left; max 1–2 trailing actions on right; collapse long titles gracefully |
| **Horizontal Chip Strip** | Category filters, topic tags | Edge-to-edge bleed with `padding-inline: 16px`, `scroll-snap-type: x proximity`, subtle right-edge fade; never truncate chips awkwardly |

---

## 3. Modals, Bottom Sheets & Drawers

- **Bottom Sheet (preferred on mobile):** Use for filters, quick pickers, contextual actions, and short forms (2–4 fields). Provide:
  - Drag handle (`36x4px` visual) + explicit Close button (`aria-label="Close"`) so keyboard/VoiceOver users never rely on swipe-only dismissal.
  - Maximum height `85dvh` with internal scroll (`overscroll-behavior-y: contain`).
- **Full-Screen View / Route:** Use for multi-step creation, complex forms, media players, or active quizzes. Never cram a multi-step wizard inside a cramped modal dialog.
- **Alert Dialog:** Reserve strictly for destructive or irreversible confirmations (2 buttons max: Cancel + explicit verb like `"Delete lesson"`).

---

## 4. Lists, Cards & Mobile Forms

- **Card density:** On mobile (`<640px`), stack dense 3-column desktop card grids into 1-column full-width cards (`gap: 12px`) or compact 2-column metric tiles. Keep at most 3 data points per list card (title, 1 metadata line, 1 status/action).
- **Touch spacing:** Keep at least `8px` gap between adjacent tappable controls (chips, icon buttons, action pills) to prevent mis-taps.
- **Readable copy:** Minimum `16px` body text (`14px` minimum only for secondary metadata), line-height `1.45–1.6`, single-column forms with top-aligned labels (never inline left labels on narrow screens).
- **Accessible gesture alternatives:** Any swipe action (swipe-to-delete, drag-to-reorder) must have a visible button or menu equivalent (`Move up` / `Remove`).

---

## 5. Five Required Mobile States

Every mobile screen must implement all five states without layout jump:
1. **Loading:** Skeleton blocks matching final card/list height; show spinner only for short button actions.
2. **Empty:** Clear icon/illustration, plain explanation, single primary CTA in thumb reach.
3. **Error:** Inline cause + `"Retry"` action button; preserve user form/quiz input.
4. **Populated:** Real-length content (test long titles, zero-count badges, 2-line wrapping).
5. **Edge / Offline:** Graceful degradation when offline, slow network (`>15s`), or system font size scaled to `1.5x–2x`.

---

## 6. React Native Layout Traps (Cross-Check)

- **Flex direction:** React Native defaults to `flexDirection: 'column'` (opposite of web CSS `row`). Always set `flexDirection: 'row'` explicitly for horizontal layouts.
- **Text wrapping:** Every string (including conditional `&&` text) must sit inside `<Text>`.
- **Safe-area ownership:** Inset each edge once per screen via `react-native-safe-area-context` (`SafeAreaView` or `useSafeAreaInsets()`), accounting for navigator headers that already inset top.
- **Native components:** Prefer `FlashList` for long lists, `Pressable` over `TouchableOpacity`, `expo-image` for cached images, and `react-native-gesture-handler` (`Gesture.Tap`) + `Reanimated` (`transform`/`opacity` only) for 60fps interactions.

