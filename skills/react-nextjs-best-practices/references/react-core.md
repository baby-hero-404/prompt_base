# React Core (any React app)

Framework-agnostic rules. Next.js specifics live in the other references. Section numbers below are local to this file.

## 1. Component Design Principles

### Component Types

| Type | Use | State |
|------|-----|-------|
| **Server** | Default. Fetch data, access DB, pass serializable props. | None (Server side) |
| **Client** | Add `use client`. Interactivity, DOM access, React hooks. | useState, effects |
| **Presentational** | UI display | Props only |
| **Container** | Logic/state | Heavy state |

### Server vs. Client Decision Rule
- **Default to Server Components**.
- Only add `'use client'` when you need: interactivity (onClick), React state (useState), browser APIs (window), or custom hooks depending on state/effects.

### Design Rules

- One responsibility per component
- Props down, events up
- Composition over inheritance
- Prefer small, focused components

---

## 2. Hook Patterns

### When to Extract Hooks

| Pattern | Extract When |
|---------|-------------|
| **useLocalStorage** | Same storage logic needed |
| **useDebounce** | Multiple debounced values |
| **useFetch** | Repeated fetch patterns |
| **useForm** | Complex form state |

### Hook Rules

- Hooks at top level only
- Same order every render
- Custom hooks start with "use"
- Clean up effects on unmount

---

## 3. State Management Selection

| Complexity | Solution |
|------------|----------|
| Simple | useState, useReducer |
| Shared local | Context |
| Server state | React Query, SWR |
| Complex global | Zustand, Redux Toolkit |

### State Placement

| Scope | Where |
|-------|-------|
| Single component | useState |
| Parent-child | Lift state up |
| Subtree | Context |
| App-wide | Global store |

---

## 4. Concurrent Rendering
Mark non-urgent updates with `useTransition` so typing and clicks stay responsive:
```tsx
const [isPending, startTransition] = useTransition();
const updateTab = (tab) => startTransition(() => setTab(tab));
```

---

## 5. Render Props vs Hooks

| Use Case | Prefer |
|----------|--------|
| Reusable logic | Custom hook |
| Render flexibility | Render props |
| Cross-cutting | Higher-order component |

---

## 6. Performance Principles

### When to Optimize

| Signal | Action |
|--------|--------|
| Slow renders | Profile first |
| Large lists | Virtualize |
| Expensive calc | useMemo |
| Stable callbacks | useCallback |

### Optimization Order

1. Check if actually slow
2. Profile with DevTools
3. Identify bottleneck
4. Apply targeted fix

---

## 7. Error Handling

### Error Boundary Usage

| Scope | Placement |
|-------|-----------|
| App-wide | Root level |
| Feature | Route/feature level |
| Component | Around risky component |

### Error Recovery

- Show fallback UI
- Log error
- Offer retry option
- Preserve user data

---

## 8. TypeScript Patterns

### Props Typing

| Pattern | Use |
|---------|-----|
| Interface | Component props |
| Type | Unions, complex |
| Generic | Reusable components |

### Common Types

| Need | Type |
|------|------|
| Children | ReactNode |
| Event handler | MouseEventHandler |
| Ref | RefObject<Element> |

---

## 9. Testing & Quality

| Level | Focus |
|-------|-------|
| Unit | Pure functions, hooks |
| Integration | Component behavior |
| E2E | User flows |

### Test Priorities

- User-visible behavior
- Edge cases

### Tooling

- **Vitest + Testing Library**: The modern standard for React unit tests.
- **Playwright**: For E2E flows and visual regression.
- **Accessibility**: Use `aria-*` attributes and test with `axe-core`.

Mandatory Quality Check (use the project's own scripts):
```bash
npx tsc --noEmit && npm run lint && npm test
```

---

## 10. Decision Checklist

- [ ] **Functional or Class?** (Always functional/hooks)
- [ ] **Server or Client Component?** (Default to server)
- [ ] **State level correct?** (Lifted high enough?)
- [ ] **Tailwind v4 tokens used?**
- [ ] **Accessibility (Aria) labels included?**
- [ ] **Error boundaries placed?**
- [ ] **Tested in both Dark & Light mode?**

---

## 11. Anti-Patterns to Avoid

| ❌ Don't | ✅ Do |
|----------|-------|
| Giant `useEffect` with many deps | Primitive hooks or server actions |
| `any` types for props | Strict Interfaces / Generics |
| Hardcoded magic numbers | Use Design Tokens (Spacing/Colors) |
| Props drilling > 3 levels | Context API or Zustand |
| Ignoring `loading` states | Suspense or Shimmer/Skeleton |

---

> **Remember:** React is about composition and user experience. Keep components small, typed, and tested.

