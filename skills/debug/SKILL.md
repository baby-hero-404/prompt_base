---
name: debug
description: "Use when the user runs /debug to investigate a bug, failure or unexpected behavior systematically before proposing a fix. Only on explicit request."
disable-model-invocation: true
reviewed: 2026-12-04
---

# /debug - Systematic Problem Investigation

$ARGUMENTS

---

## Purpose

This command activates DEBUG mode for systematic investigation of issues, errors, or unexpected behavior.

---

## Behavior

When `/debug` is triggered, follow the **6-stage gated diagnostic protocol** (do not patch before Stage 4 confirms the root cause):

1. **Stage 1 — Establish a red feedback loop:** Capture the exact error, logs, and failing command/test; confirm you can reproduce the failure deterministically.
2. **Stage 2 — Minimize the reproduction:** Strip unrelated inputs, flags, or setup until the smallest reproducible case remains.
3. **Stage 3 — Form ranked hypotheses:** List plausible causes ordered by likelihood and evidence; never guess blindly.
4. **Stage 4 — Instrument and isolate:** Add targeted logging/assertions or inspect state along the data flow to prove or falsify each hypothesis.
5. **Stage 5 — Apply the root-cause fix:** Fix the underlying defect at its seam (never mask symptoms with silent fallbacks).
6. **Stage 6 — Verify regression immunity:** Keep the minimal reproducing test as a permanent regression test and run the full relevant suite (`verification-before-completion`).

---

## Output Format

```markdown
## 🔍 Debug: [Issue]

### 1. Symptom
[What's happening]

### 2. Information Gathered
- Error: `[error message]`
- File: `[filepath]`
- Line: [line number]

### 3. Hypotheses
1. ❓ [Most likely cause]
2. ❓ [Second possibility]
3. ❓ [Less likely cause]

### 4. Investigation

**Testing hypothesis 1:**
[What I checked] → [Result]

**Testing hypothesis 2:**
[What I checked] → [Result]

### 5. Root Cause
🎯 **[Explanation of why this happened]**

### 6. Fix
```[language]
// Before
[broken code]

// After
[fixed code]
```

### 7. Prevention
🛡️ [How to prevent this in the future]
```

---

## Examples

```
/debug login not working
/debug API returns 500
/debug form doesn't submit
/debug data not saving
```

---

## Key Principles

- **Ask before assuming** - get full error context
- **Test hypotheses** - don't guess randomly
- **Explain why** - not just what to fix
- **Prevent recurrence** - add tests, validation
