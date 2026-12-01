# Mobile Web & PWA Layout Mechanics

> Rules for mobile browsers, installed PWAs, safe areas, virtual keyboards, touch inputs, and offline shell UX.

---

## 1. Viewport & Safe Areas

| Concern | Bad | Good |
|---|---|---|
| Full-height shell | `height: 100vh` (clipped behind Safari/Chrome bottom bar) | `min-height: 100vh; min-height: 100dvh;` (the `100vh` line is the fallback for browsers without `dvh`) or `100svh` for fixed-height hero |
| Notch & home indicator | Ignoring edge insets | `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">` + `env(safe-area-inset-*)` |
| Sticky bottom bar | `padding-bottom: 12px` | `padding-bottom: calc(12px + env(safe-area-inset-bottom))` |
| Horizontal overflow | Fixed widths or unclipped wide cards | `overflow-x: clip` (never `hidden` on sticky ancestors); test at `390px` and `360px` |

```css
.app-shell {
  min-height: 100dvh;
  padding-top: env(safe-area-inset-top);
  padding-left: env(safe-area-inset-left);
  padding-right: env(safe-area-inset-right);
}

.bottom-nav {
  padding-bottom: max(0.75rem, env(safe-area-inset-bottom));
}
```

---

## 2. Touch, Pointer & Scroll Behavior

- **Hover isolation:** Wrap hover styles in `@media (hover: hover) and (pointer: fine)` so tapped buttons on mobile do not stay stuck in hover state. Use `:active` or pressed scale (`scale-[0.98]`) for touch feedback.
- **Instant tap response:** Set `touch-action: manipulation` on interactive controls to remove tap delay without disabling pinch-zoom (`user-scalable=no` is an accessibility violation).
- **Overscroll containment:** Apply `overscroll-behavior-y: contain` on drawers, bottom sheets, and modals so scrolling inside a sheet does not scroll the underlying page or accidentally trigger browser pull-to-refresh.
- **Tap highlight & selection:** Keep text selectable in reading/lesson content; disable accidental selection only on custom drag handles or buttons.

---

## 3. Virtual Keyboard & Mobile Forms

- **Prevent iOS Safari auto-zoom:** Set `font-size: 16px` (`text-base`) minimum on `<input>`, `<textarea>`, and `<select>`.
- **Viewport resize behavior:** Include `interactive-widget=resizes-content` in the viewport meta tag when sticky bottom CTAs must stay visible above the software keyboard on supported mobile browsers. `interactive-widget` is Chromium-only: Safari ignores it, so also scroll the focused field into view (`element.scrollIntoView({block: 'center'})`) or size the bar from `window.visualViewport`.
- **Proper input modes:** Always pair semantic types with `inputmode`, `autocomplete`, and `enterkeyhint` (`search`, `next`, `done`, `send`).
- **Scroll into view on focus:** Ensure focused inputs inside scrollable sheets have `scroll-margin-bottom` so sticky footers never cover the active field.

---

## 4. PWA Shell, Install & Offline UX

- **Standalone mode adaptation:** Use `@media (display-mode: standalone)` to adjust top spacing and show in-app back navigation where browser back chrome is hidden.
- **Non-intrusive install prompt:** Never show a blocking install modal on first page load. Surface a dismissible install card or settings row after the user completes a meaningful action (e.g., finishing a first lesson). Remember dismissal in local storage.
- **Service worker updates:** Prompt with a quiet `"Update available — Refresh"` toast; never auto-reload mid-form, mid-video, or mid-quiz.
- **Offline & sync clarity:**
  - Show a persistent, non-blocking status pill when `navigator.onLine` is false (`"Offline — cached content available"`).
  - Disable or clearly label network-only actions instead of letting them fail silently.
  - Queue user progress/submissions in IndexedDB and show pending sync count until acknowledged.

---

## 5. Mobile Web Performance

- **Dynamic rendering budget:** Avoid heavy `backdrop-filter: blur()` stacked across scrolling cards on low-end mobile GPUs; reserve blur for single sticky headers or sheets with solid fallback.
- **Off-screen lists:** Use `content-visibility: auto` with `contain-intrinsic-size` for long lesson lists or feeds, or virtualize lists above ~50 items.
- **Media sizing:** Serve responsive `srcset`/`sizes` images with explicit `aspect-ratio` to keep CLS < 0.1 on slow 3G/4G connections.

