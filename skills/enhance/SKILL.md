---
name: enhance
description: "Use when the user runs /enhance to extend an existing feature with a minimal, backward-compatible change set. Only on explicit request."
disable-model-invocation: true
---

# /enhance - Feature Enhancement

$ARGUMENTS

---

## Behavior

1. Analyze existing code structure and affected dependencies.
2. Formulate minimal invasive change set.
3. Apply changes ensuring backward compatibility.
4. Verify tests pass.
5. Clean the change set with `code-cleanup`, `code-simplifier`, `dead-code-removal`, `test-hygiene`, `code-review`, and `verification-before-completion` before reporting done.
