# Design: Frontend/UI Skill Group Enhancement

## Method
1. **Audit pass** (read-only): run AUD-1..6 on each skill and fill the audit table below.
2. **Learn pass**: for each source, fill a keep/skip table. Keep only rules that change an agent's behavior and are not already covered.
3. **Decision gate**: present restructure options; user approves each one.
4. **Apply**, one skill at a time, running `make skill-check` and the trigger test after each.

## Audit table (T1, 2026-12-01; measured with `wc`, `grep`, `skill_contract.py`)
AUD-5 (ranked rules with examples) is judged per skill in the apply step, so it is blank here.

| Skill | AUD-1 `reviewed:` | AUD-2 lines | AUD-3 contract | AUD-4 trigger cases (pos / neg) | AUD-6 overlap | Finding |
|---|---|---|---|---|---|---|
| react-patterns | missing | 148 (cap 150) | pass | 3 / 0 | `nextjs-best-practices/references/react19-and-composition.md` repeats sections 4-5 | Merge target (decision A) |
| nextjs-best-practices | missing | 113 | pass | 3 / 0 | same as above | Merge target (decision A) |
| webapp-testing | missing | 137 | pass, but see below | 3 / 0 | `ux-ui-pro-max/references/ui-ux-audit.md` | **Defect:** the Runtime Scripts table names `scripts/playwright_runner.py`, which does not exist (`skills/webapp-testing/scripts/` is missing). The `contract:ignore` markers hide it from the gate. Also mixes testing and auditing (decision C) |
| flutter-best-practices | missing | 109 | pass | 4 / 0 | none found | Diff against `references/flutter-agent-skill/` in T6 |
| flutter-flame-games | missing | 137 | pass | 2 / 0 | none found | Same diff; only 2 trigger cases |
| stitch-prompt-gen | missing | 73 | pass | **0** / 0 | overlaps `ux-ui-pro-max` steps 1-4 | Merge target (decision B) |

Archived `agents/frontend-specialist.md` names `react-patterns` and `nextjs-best-practices`; it is inactive, so only `ARCHITECTURE.md` lines 96 and 99 need updating after the merge.

## Source filter (T2, 2026-12-01)
Commits and licenses are in `docs/discovery/DISCOVERY-mobile-ui-ux.md` section 2; `flutter-agent-skill` is at `2a82faa` (2026-02-04).

| Source | Candidate | Adopted | Skipped (reason) |
|---|---|---|---|
| Vercel `react-best-practices` (70 rules, 8 categories) | react-nextjs | Nothing new: the priority order (waterfalls, bundle, server, client data, re-renders) already matches the merged skill's table | Per-rule files: too large to load; the references already carry the high-impact rules |
| Vercel `react-native-skills` | mobile-design | Native navigators and `contentInsetAdjustmentBehavior` rules (missing before), added to `performance-react-native.md` | FlashList, Pressable, expo-image, Gesture.Tap: already present. Monorepo, fonts and menu rules: out of scope |
| Vercel `composition-patterns`, `react-view-transitions` | react-nextjs | Not copied: composition is already in `react19-and-composition.md` | View Transitions: experimental API, revisit when stable |
| Anthropic `webapp-testing` | webapp-testing | Decision tree and "reconnaissance, then action" | `scripts/with_server.py` (extra code to review); replaced by Playwright's built-in `webServer`. `networkidle` as the default wait: Playwright discourages it |
| Anthropic `frontend-design` | ux-ui-pro-max | Already adopted in `mobile-ui-ux-enhance` (two-pass plan, copy rules) | Nothing further |
| `flutter-agent-skill` | flutter-* | `platform-channels.md` (our own shorter version) | Its other references: our versions are newer and cover the same topics (Riverpod/BLoC, layout, testing, Flame audio/particles) |
| taste-skill, ui-ux-pro-max-skill, designed-by-ai | ux-ui-pro-max | Done in `mobile-ui-ux-enhance` | Sleek API dependency |

## Decisions at the gate (user, 2026-12-01)
| # | Decision | Plan |
|---|---|---|
| A | Merge `react-patterns` and `nextjs-best-practices` into one skill | New name `react-nextjs-best-practices` (name follows the `*-best-practices` convention; renaming is allowed by D). `SKILL.md` <= 150 lines with the Next.js workflow (Step 0, NEVER list, priority order) first and the React core rules compact. The old `references/` files merge into one set; `react19-and-composition.md` becomes the single owner of React 19 and composition. The union of both skills' triggers is kept. Both old skills move to the archive |
| B | Merge `stitch-prompt-gen` into `ux-ui-pro-max` | Its 7-prompt pipeline becomes `ux-ui-pro-max/references/stitch-prompts.md` (with `phase-templates.md` content). The `stitch` triggers move to `ux-ui-pro-max`. The old skill is archived. Adds 3 trigger cases for stitch prompts |
| C | Split `webapp-testing` | `webapp-testing` keeps E2E, Playwright, pyramid, visual and API testing. New `webapp-audit` takes the deep-audit flow of a **running** app: discovery, route map, a11y/performance/responsive checks across 390/768/1024/1440, and findings output. `ux-ui-pro-max/references/ui-ux-audit.md` stays the **source-level** (`file:line`) audit; each side links to the other once |
| D | Renaming allowed | Used for A (new name) and C (new skill name). No other renames |

Safety (R4): archived skills are moved, not deleted, so any step can be undone. The merged skills keep every old trigger word so users who type the old names still get routed (`scripts/trigger_test.py` covers this).

## Constraints
- `SKILL.md` stays <= 150 lines; new content goes to `references/` and is loaded selectively.
- After any skill change run `make registry` (R9) and refresh `docs/ai/manifest.json`.
- Skill text must not copy upstream wording; record the license per source (NFR-4).
