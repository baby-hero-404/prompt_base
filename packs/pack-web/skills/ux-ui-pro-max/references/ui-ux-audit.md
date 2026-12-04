# Web & Mobile UI/UX Audit Guidelines

> Structured quality review for web apps, PWAs, and mobile interfaces. Run before shipping or when reviewing existing UI code.

---

## How to Run an Audit

1. Inspect the target files (layout, styles, components, forms, navigation).
2. Check every rule below across desktop (`1440px`, `1024px`), tablet (`768px`), and mobile (`390px` / `360px`) viewports.
3. Report findings strictly with `file:line` references, severity, violated rule, and concrete fix.

```
[CRITICAL] src/components/BottomNav.tsx:24 — Icon-only button lacks accessible name.
  Fix: Add aria-label="Search courses" and ensure min 44x44px hit area.
```

---

## 1. Accessibility & Semantics (CRITICAL)

- **Text & UI contrast:** Normal text >= 4.5:1; large text (>= 24px or >= 18.5px bold) and UI controls/focus rings >= 3:1.
- **Focus visibility:** Never strip `:focus` / `:focus-visible` outlines without a high-contrast replacement ring.
- **Accessible names:** Every icon-only button, link, or toggle has `aria-label` (web) or `accessibilityLabel` (native); decorative SVGs/icons are hidden (`aria-hidden="true"`).
- **Semantic controls:** Use `<button>` for actions and `<a href>` for navigation — never clickable `<div>`/`<span>` without role and keyboard handlers.
- **Form labels:** Every input has a visible `<label for>` (not placeholder-only) and links errors via `aria-describedby` + `role="alert"` / `aria-live="polite"`.
- **Motion safety:** Wrap non-trivial transitions and animations in `@media (prefers-reduced-motion: reduce)` fallbacks.

---

## 2. Responsive & Mobile Ergonomics (HIGH)

- **No horizontal overflow:** Page and cards fit `360px` and `390px` viewports cleanly without horizontal scrollbars.
- **Dynamic viewport & safe areas:** Use `min-h-[100dvh]` (not `h-screen` / `100vh`) and apply `env(safe-area-inset-bottom)` on sticky bottom bars/sheets with `viewport-fit=cover`.
- **Touch target floor:** Interactive controls are at least `44x44px` (`48dp` Android) with >= `8px` spacing between adjacent targets.
- **Touch vs hover isolation:** Interactive hover effects sit inside `@media (hover: hover) and (pointer: fine)` so touch taps do not stick.
- **Input zoom & keyboard:** Mobile `<input>`/`<textarea>`/`<select>` use `>= 16px` font size; focused fields remain visible above the software keyboard.
- **Non-gesture alternatives:** Every swipe, drag, or long-press action has an explicit visible button or menu path.

---

## 3. Forms, States & UX Copy (HIGH)

- **Five required states:** Loading (skeleton matching layout), Empty (explanation + CTA), Error (plain cause + recovery action + preserved input), Populated, and Edge (long strings, 0/999+ counts, offline).
- **Validation timing:** Validate on blur or submit (not aggressive error flashes on first keystroke); disable submit and show progress during async requests.
- **Copy clarity:** Active-voice CTAs (`"Save changes"`, not `"Submit"`), consistent verb from button to toast (`"Publish"` -> `"Published"`), plain user terms, and non-apologetic error messages with next steps.

---

## 4. Visual Consistency & Anti-Slop (MEDIUM)

- **Token discipline:** Single primary accent, consistent corner-radius scale, max 2 typefaces, no arbitrary raw hex sprawl outside design tokens.
- **Typography craft:** Display text (`>= 32px`) uses negative tracking; body prose stays under `75ch` (`65ch` on mobile reading views) with `1.5–1.7` line height; avoid gratuitous ALL-CAPS eyebrow labels or `'→'` appended to every link.
- **No AI defaults:** No unprompted `#6366f1` indigo accents, no two-stop hero trust gradients, no emoji icons in UI chrome, no placeholder text or invented metrics.

---

## 5. Performance & Layout Stability (MEDIUM)

- **Zero layout shift (`CLS < 0.1`):** Images, avatars, skeletons, and embeds declare explicit `aspect-ratio` or width/height.
- **Compositor-only motion:** Animate `transform` and `opacity` only (`150–300ms`); never animate `width`, `height`, `top`, or `left`.
- **Virtualized long lists:** Lists over ~50 items use `content-visibility: auto` (web) or `FlashList`/`FlatList` (native).

