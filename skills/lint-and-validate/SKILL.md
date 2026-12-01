---
name: lint-and-validate
description: "Use when you have modified code to run automatic quality control, linting, formatting, or static analysis checks. Triggers on lint, validate, format, check."
allowed-tools: Read, Glob, Grep, Bash
---

# Lint and Validate Skill

> **MANDATORY:** Run appropriate validation tools after EVERY code change. Do not finish a task until the code is error-free.

### Procedures by Ecosystem

#### Node.js / TypeScript
1. **Lint/Fix:** `npm run lint` or `npx eslint "path" --fix`
2. **Types:** `npx tsc --noEmit`
3. **Security:** `npm audit --audit-level=high`

#### Python
1. **Linter (Ruff):** `ruff check "path" --fix` (Fast & Modern)
2. **Security (Bandit):** `bandit -r "path" -ll`
3. **Types (MyPy):** `mypy "path"`

## The Quality Loop
1. **Write/Edit Code**
2. **Run Audit:** `npm run lint && npx tsc --noEmit`
3. **Analyze Report:** Check the "FINAL AUDIT REPORT" section.
4. **Fix & Repeat:** Submitting code with "FINAL AUDIT" failures is NOT allowed.

## Error Handling
- If `lint` fails: Fix the style or syntax issues immediately.
- If `tsc` fails: Correct type mismatches before proceeding.
- If no tool is configured: Check the project root for `eslint.config.*` (flat config; ESLint 10 no longer reads `.eslintrc*`), `biome.json`, `tsconfig.json`, `pyproject.toml` and suggest creating one.
- For unused code, files, and dependencies, see the tool table in `dead-code-removal`.

---
**Strict Rule:** No code should be committed or reported as "done" without passing these checks.

---

## Scripts

<!-- contract:ignore -->
| Script | Purpose | Command |
|--------|---------|---------|
| `tools/lint_runner.py` | Unified lint check | `python tools/lint_runner.py <project_path>` |
| `tools/type_coverage.py` | Type coverage analysis | `python tools/type_coverage.py <project_path>` |
<!-- /contract:ignore -->

