---
name: webapp-testing
description: "Use when writing, running or debugging automated web application tests: Playwright E2E specs, flaky end-to-end tests, test selectors, visual regression, or API tests. Triggers on e2e, playwright, end-to-end, flaky e2e, test selectors, visual regression, browser test."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
reviewed: 2026-12-01
---

# Web App Testing

> Test user-visible behavior with stable locators and web-first assertions. To audit a running app for quality (accessibility, responsive, console errors), use the webapp-audit skill instead.

## 0. Pick the approach

```
Static HTML file?            -> open it with a file:// URL; read the HTML to find selectors
Dynamic app, server down?    -> let Playwright start it: `webServer` in playwright.config
                                (command, url, reuseExistingServer: !process.env.CI)
Dynamic app, server running? -> reconnaissance first, then act (below)
```

Reconnaissance, then action: load the page, wait for the visible state you need (`expect(locator).toBeVisible()`), take a screenshot or read `page.getByRole(...)` candidates, choose locators from what is actually rendered, then write the actions. Never guess selectors from source alone on a dynamic app.

Requires: `npm i -D @playwright/test && npx playwright install chromium` (project-local; ask before adding the dependency).

## Locator and wait rules

| Do | Don't |
|---|---|
| `getByRole`, `getByLabel`, `getByText`, then `data-testid` | Long CSS or XPath chains tied to layout |
| Web-first assertions: `await expect(locator).toHaveText(...)` (auto-wait and retry) | `waitForTimeout(...)` sleeps |
| Wait on a visible result of the action | Rely on `networkidle` alone: apps with polling or websockets never reach it |
| Capture `page.on('console')` and `pageerror` in a fixture; fail on unexpected errors | Ignore console errors |
| Reset state per test (fresh context, seeded data) | Share state between tests |

## 1. Testing Pyramid for Web

```
        /\          E2E (Few)
       /  \         Critical user flows
      /----\
     /      \       Integration (Some)
    /--------\      API, data flow
   /          \
  /------------\    Component (Many)
                    Individual UI pieces
```

---

## 2. E2E Test Principles

### What to Test

| Priority | Tests |
|----------|-------|
| 1 | Happy path user flows |
| 2 | Authentication flows |
| 3 | Critical business actions |
| 4 | Error handling |

### E2E Best Practices

| Practice | Why |
|----------|-----|
| Use data-testid | Stable selectors |
| Wait for elements | Avoid flaky tests |
| Clean state | Independent tests |
| Avoid implementation details | Test user behavior |

---

## 3. Playwright Principles

### Core Concepts

| Concept | Use |
|---------|-----|
| Page Object Model | Encapsulate page logic |
| Fixtures | Reusable test setup |
| Assertions | Built-in auto-wait |
| Trace Viewer | Debug failures |

### Configuration

| Setting | Recommendation |
|---------|----------------|
| Retries | 2 on CI |
| Trace | on-first-retry |
| Screenshots | on-failure |
| Video | retain-on-failure |

---

## 4. Visual Testing

### When to Use

| Scenario | Value |
|----------|-------|
| Design system | High |
| Marketing pages | High |
| Component library | Medium |
| Dynamic content | Lower |

### Strategy

- Baseline screenshots
- Compare on changes
- Review visual diffs
- Update intentional changes

---

## 5. API Testing Principles

Use Playwright `request` or your HTTP client for contract checks; see `references/extended-reference.md` for coverage areas, file layout, CI, and anti-patterns.

## Extended References
For less-frequently-needed detail, see [`references/extended-reference.md`](references/extended-reference.md):
- Coverage Areas
- 7. Test Organization
- File Structure
- Naming Convention
- 8. CI Integration
- Pipeline Steps
- Parallelization
- 9. Anti-Patterns
