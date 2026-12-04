---
name: webapp-audit
description: "Use when auditing a running web app or live site for quality: accessibility, responsive layout at 390/768/1024/1440, console and network errors, broken routes, keyboard flow, loading/empty/error states, and basic performance. Triggers on audit running app, qa sweep, live site audit, responsive check, console errors, broken links, lighthouse, axe."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
reviewed: 2026-12-01
---

# Web App Audit (running app)

> Find problems by using the app, not by reading its code. For source-level `file:line` review use the ux-ui-pro-max skill (its UI/UX audit reference). To write automated tests from findings use the webapp-testing skill.

## Step 0: Scope (ask only what you cannot find)

1. Base URL and how to start it (`package.json` scripts, README). Never audit a production site you were not told to touch; read-only browsing only.
2. Routes to cover: scan `app/`, `pages/`, router files, `sitemap.xml`. Build a route list before testing anything.
3. Auth: use a test account the user provides. Never read or reuse real credentials.

## Method

1. **Map**: list routes, forms, and key flows.
2. **Sweep**: for each route open it at 1440, 1024, 768 and 390 px wide. Record screenshots under `audit/<date>/` (workspace, not committed unless asked).
3. **Check** each route against the table below.
4. **Report** using the finding format. Do not fix during the sweep; fixes come after the report is approved.

| Area | Check | How |
|---|---|---|
| Console and network | No uncaught errors, no failed requests (4xx/5xx), no mixed content | Capture `console`, `pageerror`, `requestfailed`, `response` events |
| Layout | No horizontal scroll, no clipped or overlapping content at each width; sticky bars clear the safe area | Screenshot per width; `document.documentElement.scrollWidth <= innerWidth` |
| Keyboard | Tab order follows reading order, focus ring always visible, no focus trap, Esc closes overlays | Tab through the page |
| Accessibility | Names on icon buttons, labels on inputs, one `h1`, contrast >= 4.5:1, landmarks | Accessibility tree snapshot; axe-core if the project already has it |
| States | Loading, empty, error, and offline states exist and make sense | Throttle or block requests; submit bad input |
| Forms | Inline errors tied to fields, input font >= 16px on mobile, submit disabled only while pending | Fill and submit |
| Touch | Targets >= 44x44 px with spacing; hover-only features have a tap equivalent | Emulate a touch device |
| Performance | LCP < 2.5s, CLS < 0.1, no large unoptimized images | Lighthouse or browser performance trace, if available; say "not measured" otherwise |

Optional tools (Lighthouse CLI, `@axe-core/playwright`) are dependencies: ask before installing (R2).

## Finding format

```
[SEVERITY] <route> @<width>px — <what is wrong>
  Evidence: <screenshot path or console line>
  Fix: <one concrete change>
```

Severity: CRITICAL (blocks a task or fails accessibility basics), HIGH (broken at one width or state), MEDIUM (inconsistent or slow), LOW (polish). End with counts per severity and routes not covered.

## NEVER

- Report a finding without evidence you observed.
- Claim "no issues" for a route or width you did not open.
- Submit destructive actions (delete, pay, send) on a live system.
- Install tools globally or run unread scripts from the project.

## Task Progress

- [ ] Route list built
- [ ] 4 widths swept per route
- [ ] Console/network captured
- [ ] Keyboard and states checked
- [ ] Report written with counts and gaps
