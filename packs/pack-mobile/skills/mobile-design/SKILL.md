---
name: mobile-design
description: "Use when designing or building mobile web, PWA, Edu PWA, React Native, Flutter, or native iOS/Android layouts, touch interactions, navigation, and mobile UX. Triggers on mobile design, mobile layout, mobile ux, pwa, responsive mobile, react native, swiftui, jetpack compose, edu pwa, bottom navigation."
allowed-tools: Read, Glob, Grep, Bash
reviewed: 2026-12-01
references: [mobile-web-and-pwa.md, mobile-screen-patterns.md, edu-pwa-patterns.md, mobile-design-thinking.md, touch-psychology.md, performance-universal.md, performance-react-native.md, performance-flutter.md, mobile-backend.md, mobile-testing.md, mobile-debugging.md, mobile-navigation.md, mobile-typography.md, mobile-color-system.md, decision-trees.md, ios-design-system.md, ios-patterns-and-components.md, android-material-3.md, android-patterns-and-components.md, spatial-and-voice.md]
---

# Mobile Design System (Web, PWA & Native)

> **Philosophy:** Touch-first. Thumb-ergonomic. Offline-capable. Platform-respectful.
> **Core Principle:** Mobile is NOT a shrunken desktop. Design for `360–430px` viewports, real thumbs, virtual keyboards, and unreliable networks.

---

## Step 0: Detect Target & Constraints First

Inspect the project (`package.json`, `manifest.webmanifest`, `pubspec.yaml`, `app.json`, existing CSS/tokens) before choosing patterns:
1. **Runtime:** Mobile Web / PWA (Next.js, React, Vue, Tailwind) vs. Cross-platform Native (React Native / Expo, Flutter) vs. Pure Native (SwiftUI, Jetpack Compose).
2. **Existing tokens & design system:** Follow existing project tokens first (palette, typography scale, contrast `>=4.5:1`, 5 required states, and `file:line` UI audit below)<!-- contract:ignore -->; optionally pair with `ux-ui-pro-max` skill when `pack-web` is installed<!-- /contract:ignore -->.
3. **Clarify only when genuinely ambiguous:** Ask platform/framework only if the repo does not reveal it.

---

## NEVER Do (Mobile & PWA Footguns)

- **Web/PWA `100vh` trap:** Never use `height: 100vh` for full-screen mobile shells; use `min-height: 100dvh` (`min-h-[100dvh]`) and `env(safe-area-inset-*)` with `viewport-fit=cover`.
- **iOS auto-zoom & keyboard occlusion:** Never set `<input>`/`<textarea>`/`<select>` below `16px`; never let sticky bottom bars cover focused fields.
- **Sticky `:hover` on touch:** Never ship bare `:hover` effects without `@media (hover: hover) and (pointer: fine)`.
- **Undersized or cramped touch targets:** Never ship targets `< 44x44px` (iOS/WCAG AAA) or `< 48x48dp` (Android M3), or adjacent touchables with `< 8px` gap.
- **Gesture-only actions:** Never hide delete/reorder/dismiss behind swipe-only gestures without a visible button/menu alternative.
- **React Native silent traps:** Never assume web `flexDirection: 'row'` (RN defaults to `'column'`), never render bare strings outside `<Text>`, never use `ScrollView` for long lists (`FlashList`/`FlatList`), and never store tokens in `AsyncStorage` (use `SecureStore`/`Keychain`).
- **Offline illusion:** Never let PWA/mobile actions fail silently offline; render queued/cached/retry states explicitly.

---

## Core Mobile Rules

1. **Thumb-zone primary action:** Place primary CTAs and bottom navigation (3–5 labeled items) in the bottom ergonomic arc; reserve top bars for title, back, and secondary utilities.
2. **Focus mode hides chrome:** Hide bottom tab bars during active quizzes, lesson players, onboarding, or checkout flows to prevent mis-taps.
3. **Five required states:** Every data-driven mobile screen handles Loading (skeleton), Empty (CTA), Error (cause + retry), Populated, and Edge/Offline.
4. **Platform fidelity:** Match iOS HIG / Android Material 3 conventions for native apps; adapt bottom tabs into side rails on tablet/desktop (`>=768px`) for PWAs.

---

## Selective Loading (Load Only What You Need)

| Task / Concern | Load Reference |
|---|---|
| Mobile Web & PWA (safe area, `100dvh`, keyboard, touch CSS, offline) | `references/mobile-web-and-pwa.md` |
| Mobile-first screen skeletons, bottom nav, sheets, RN layout traps | `references/mobile-screen-patterns.md` |
| Edu PWA (lesson player, quiz flow, progress/streak, offline sync) | `references/edu-pwa-patterns.md` |
| Anti-default thinking & component decomposition | `references/mobile-design-thinking.md` |
| Touch psychology, Fitts' Law, thumb zones, haptics | `references/touch-psychology.md` |
| Navigation stacks, tabs, drawers, deep links | `references/mobile-navigation.md` |
| Native iOS (HIG, SF Pro, Dynamic Type, patterns) | `references/ios-design-system.md`, `references/ios-patterns-and-components.md` |
| Native Android (Material 3, dynamic color, patterns) | `references/android-material-3.md`, `references/android-patterns-and-components.md` |
| Framework selection, state & offline decision trees | `references/decision-trees.md` |
| Typography & color systems for mobile | `references/mobile-typography.md`, `references/mobile-color-system.md` |
| Performance (universal, React Native, Flutter) | `references/performance-universal.md`, `references/performance-react-native.md`, `references/performance-flutter.md` |
| Offline sync, push, testing & debugging | `references/mobile-backend.md`, `references/mobile-testing.md`, `references/mobile-debugging.md` |
| Spatial (visionOS/XR) & Voice UI | `references/spatial-and-voice.md` |

---

## Task Progress Checklist

- [ ] Platform, stack, and design tokens verified from project files
- [ ] Screen decomposed for thumb zone, touch targets (`>=44px`/`48dp`), and safe areas
- [ ] All 5 states (loading, empty, error, populated, offline/edge) implemented
- [ ] Tested at `360px`/`390px` mobile, `768px` tablet, and `1024px+` desktop (if PWA/web)
- [ ] Final UI/UX audit run locally: verify contrast (`>=4.5:1` / `>=3:1` large), touch targets (`>=44x44px` / `>=48dp`), all 5 states, typography/token consistency, and zero console/layout overflows with `file:line` evidence<!-- contract:ignore --> (optional deeper audit when `pack-web` is installed: `ux-ui-pro-max` skill `packs/pack-web/skills/ux-ui-pro-max/references/ui-ux-audit.md`)<!-- /contract:ignore -->
