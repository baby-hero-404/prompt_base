# Prompt Base

Prompt Base is a framework of global rules and skills for AI coding assistants: **Claude Code**, **Antigravity** and **Codex CLI**. Install it once and every project you open gets the same safety rules, request workflow and on-demand skills. It is built for any individual developer to install as their own assistant setup: nothing in this repo is personal, and install never deletes or overwrites files it did not write.

## 🚀 Install

```bash
git clone https://github.com/baby-hero-404/prompt_base
cd prompt_base
make install                              # all skills; terminal checklist for developer tools
make install PACKS=web,backend            # core skills plus the web and backend packs
make install PACKS=none DEV_TOOLS=no       # core skills only
```

Re-run `make install` after `git pull` to update the full installation. Use `PACKS=` to reuse the selection saved in `~/.agents/prompt_base/installed.json`. The core installation requires Python 3.9+ and `make`.

In a terminal, `make install` opens a checklist for the developer tools, all preselected; toggle any tool before confirming. Use `DEV_TOOLS=yes` to select all without prompting or `DEV_TOOLS=no` to skip that stage. Without a terminal the stage is skipped unless `DEV_TOOLS=yes`. See [Optional developer tools](docs/developer-tools.md) for purposes, compatibility, and privacy settings.

### What install writes

| | Claude Code | Antigravity | Codex CLI |
|---|---|---|---|
| Rules | `~/.claude/CLAUDE.md` | `~/.gemini/GEMINI.md` | `~/.codex/AGENTS.md` |
| Skills | `~/.claude/skills/` | `~/.gemini/config/skills/` | `~/.agents/skills/` |
| Hooks (merged) | `~/.claude/settings.json` | `~/.gemini/config/hooks.json` | — |
| Shared tools | `~/.agents/tools/` | `~/.agents/tools/` | `~/.agents/tools/` |

- **Rules** go between `<!-- prompt-base:start -->` and `<!-- prompt-base:end -->` markers. Your own text outside the markers is kept. A rules file without markers is backed up once to `<file>.pb-backup` before the block is added.
- **Skills and agents**: every path install writes is recorded in `~/.agents/prompt_base/installed.json`. The record also holds a hash of every file written, so a reinstall replaces only files you have not edited: files you add or change inside an installed skill folder stay, and a skill removed from this repo disappears from your install. A folder or file with the same name that install did not write is skipped, not overwritten; the same holds for `~/.agents/tools`.
- **Hooks** are merged into your settings; your own entries stay.
- **Upgrading from an older version** (which copied the whole repo into each tool folder): the first run checks for a legacy Prompt Base footprint and removes/replaces an unrecorded skill directory only when its entire tree matches a known Prompt Base version—customized or extra-file directories stay untouched. Earlier versions also copied untracked files from your clone (for example `.env`, `.tmp/`, `.tokensave/`, `.claude/`) into `~/.claude`, `~/.gemini` and `~/.codex`; install cannot prove those are its own, so check and delete them by hand.

### Personal preferences (optional)

Copy [`docs/personal-template.md`](docs/personal-template.md) to `~/.agents/personal.md` and edit it (reply language, working style, stack defaults). `make install` adds it to every tool's rules under "Personal preferences". It stays on your machine.

---

## 🏗️ How it fits together

| Layer | Lives in | Loads |
|---|---|---|
| **Rules** | [`AGENTS.md`](AGENTS.md), the single source, rendered into each tool's rules file | Always |
| **Skills** | [`skills/*/SKILL.md`](skills/) (core) and [`packs/pack-*/skills/*/SKILL.md`](packs/) (optional packs) | Description always; body when the task matches it or you run it |
| **Personal layer** | `~/.agents/personal.md` (yours, never in the repo) | Always, inside the rules block |
| **Project memory** | `docs/ai/` (`PROFILE.md`, `DOMAIN.md`, `GLOSSARY.md`, `adr/`) inside each project, opt-in via `/init-memory` | Per project |
| **Shared tools** | [`tools/`](tools/) → `~/.agents/tools/` (memory, trust, verify gate) | Called by hooks and skills |

The framework is global; memory is per project. A project's own rules (`AGENTS.md`, `CLAUDE.md`, `.claude/rules/`) stay in that project.

---

## 📖 Usage

### Rules (always active)

[`AGENTS.md`](AGENTS.md) applies to every conversation:

- Request classification (question → simple edit → complex build), with Grilling Protocol alignment (`grilling`) and an OpenSpec plan before complex work
- Prompt-injection and supply-chain safety: only the user gives instructions, new dependencies are untrusted, never run unread scripts
- Protecting secrets and confirming anything destructive
- File-dependency awareness, documentation and testing before "done"

### Skills (matched automatically)

Describe what you want; the assistant loads the matching skill.

- "Design a landing page" → `ux-ui-pro-max`
- "Refactor this Python API" → `python-best-practices`
- "Write unit tests for this module" → `testing-patterns`

### Skills you run by name

These skills only run when you call them: `/<name>` in Claude Code and Antigravity, `$<name>` in Codex.

| Command | What it does |
|---|---|
| `/brainstorm [topic]` | Explore several approaches with trade-offs before building |
| `/build-skill [topic]` | Research, then create or upgrade a skill |
| `/cleanup` | Clean up your own change after a task, or a repository-wide sweep on request |
| `/create [app]` | Build a new application through the `app-builder` pipeline |
| `/create-skill [name]` | Scaffold a new skill |
| `/debug [issue]` | 6-stage gated root-cause investigation |
| `/deploy` | Production deployment with pre-flight checks (always confirms first) |
| `/enhance [feature]` | Add to or improve existing code in tracer-bullet increments |
| `/grill-me [proposal]` | Decision-tree alignment interview before acting |
| `/grill-with-docs [design]` | Engineering alignment interview updating `GLOSSARY.md`, `DOMAIN.md`, and ADRs |
| `/handoff` | Compact the session into a structured resume packet |
| `/init-context` | Read-only project survey at the start of a session |
| `/init-memory` | Opt-in persistent project memory in `docs/ai/` (including `GLOSSARY.md`) |
| `/record-decision` | Record an architecture decision (ADR) into project memory |
| `/retro` | Post-session operational audit ranked by severity |
| `/wait-what` | Plain-language context recovery anchored in `docs/ai/GLOSSARY.md` |

Planning, code review and testing are regular skills (`openspec-authoring`, `code-review`, `testing-patterns`, …) that load when the task calls for them.

### Codex CLI

Type `/skills` inside `codex` to browse skills, or call one directly:

```bash
$code-review Review my authentication module.
$ux-ui-pro-max Design a dark mode dashboard for an e-commerce platform.
```

---

## 🛠️ Framework features

- **61 skills (46 core + 15 in 4 optional domain packs)**: lean core methodology/governance plus installable `web`, `backend`, `mobile`, and `specialty` packs (`PACKS=...`).
- **⚡ Token efficiency**: only skill descriptions load up front; bodies and reference files load section by section.
- **🛡️ Safety rules**: prompt-injection, supply-chain and secret protection on by default.
- **🧠 Opt-in project memory**: profile, invariants, ADRs and recall hooks per project (`/init-memory`).
- **🚦 Recommended flows**: pipelines by task size (see [Scenario Flows](ARCHITECTURE.md#-recommended-flows)).

---

## 🧠 Creating Your Own Skills (Quick Guide)

Skills are modular knowledge packages that the AI loads on-demand based on user intent.

1. **Scaffold:** Run `make new-skill NAME=<your-skill-name> DESCRIPTION="Use when ..."` (or `/create-skill`) to generate the folder and `SKILL.md`.
2. **Edit:** Add your knowledge, tables, and code snippets to the generated `SKILL.md`.
3. **Verify:** Run `make skill-check SKILL=<name>` to pass the 3-Tier Quality Gates (Lint, Trigger Precision, Contract Check).
4. **Evaluate (Optional):** Run `make skill-eval SKILL=<name>` to run an LLM-as-judge regression test if your skill has `eval: required`. 
   *(Note: requires `GEMINI_API_KEY` in your `.env` file. You can also override the default model by setting `GEMINI_MODEL="gemini-2.0-flash"`).*

5. **Install:** Run `make install` to copy it to every tool.
6. **Keep the set lean:** Run `make skill-usage` to see which skills are actually loaded (Claude Code, Codex, Antigravity logs), what each costs in tokens, and which to keep, refresh, slim or archive. Archive unused ones with `make skill-archive SKILL=<name>`; bring one back with `make skill-restore SKILL=<name>`, then refresh it with `/build-skill`.

👉 For full instructions, templates, and best practices, refer to the detailed [**Skills Guide**](docs/skills-guide.md).

---

## 🔗 Documentation

- [Architecture](ARCHITECTURE.md): how the system works, install model, file dependencies.
- [Optional developer tools](docs/developer-tools.md) explains each tool and how installation and privacy settings work.
- [Component Guide](docs/components.md): rules, skills and the skill loading protocol.
- [Rules (AGENTS.md)](AGENTS.md): the global rules and request classification.
- [Skills Guide](docs/skills-guide.md): building and customizing your own skills.
- [Quality Gates Summary](docs/quality-gates-summary.md): every test and verification pipeline.

---

## 🙏 Acknowledgments & External References

This framework's rigorous process execution, strict behavioral gates, and specialized domain skills are inspired by and adapted from leading open-source projects and engineering doctrines:

- **Core Methodology & Socratic Gates**: Adapted from **[obra/superpowers](https://github.com/obra/superpowers)** (TDD, systematic debugging, planning, and multi-agent coordination).
- **Token Efficiency & JIT Protocols**: Adapted from **[JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman)** (terse output compression, dynamic section-level context filtering) and **[rtk-ai/rtk](https://github.com/rtk-ai/rtk)** (terminal output compression; the `rtk-token-killer` skill is archived in `archive/skills/`).
- **Design Intelligence & Craft Rules**: Adapted from **[OpenDesign](https://github.com/nexu-io/open-design)** (`taste-skill`, universal craft rules for typography/color/motion, and 151 portable design systems).
- **Next.js & React 19 Best Practices**: Adapted from **[vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills)** (70 atomic performance rules, eliminating waterfalls, server actions security, `after()` API) and **[gohypergiant/agent-skills](https://github.com/gohypergiant/agent-skills)** (`accelint-react-best-practices`, "NEVER Do React" anti-patterns catalog, React Compiler gating).
- **Flutter & Mobile Architecture**: Adapted from Google's **[flutter/agent-plugins](https://github.com/flutter/agent-plugins)** (layout constraint diagnostics, task verification loops) and **[Mauriciog87/flutter-agent-skill](https://github.com/Mauriciog87/flutter-agent-skill)** (Three-Layer MVVM architecture, Riverpod/BLoC state matrix, memory disposal lifecycle, and Flame 2D game development).
- **Golang Enterprise Engineering**: Adapted from **[cexll/golang-base-practices-skills](https://github.com/cexll/golang-base-practices-skills)** (4-layer DDD architecture, closure-based GORM transaction safety, `errgroup` concurrency, table-driven testing) and **[mfmezger/ai_agent_dotfiles](https://github.com/mfmezger/ai_agent_dotfiles)** ("Concrete types first", caller-defined minimal interfaces, context hygiene, and critical Go footguns catalog).
- **Codebase Cleanup Lifecycle**: Adapted from **[davidfstr/revise-skill](https://github.com/davidfstr/revise-skill)** (boundaries for each fix, verify before delete), **[rohitg00/pro-workflow](https://github.com/rohitg00/pro-workflow)** (`deslop` checklist, verified-findings review) and **[github/awesome-copilot](https://github.com/github/awesome-copilot)** (revert on failed tests, test-gap evidence standards).

### 📚 Reference Repositories & Discovery Reports

| Repository | Domain / Focus | Key Contributions | Discovery Report |
|---|---|---|---|
| [obra/superpowers](https://github.com/obra/superpowers) | Methodology & Workflows | TDD, planning, systematic debugging, behavioral gates | — |
| [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) | Token Compression | Terse mode, JIT v2 markdown section filtering | [DISCOVERY-caveman.md](docs/discovery/DISCOVERY-caveman.md) |
| [rtk-ai/rtk](https://github.com/rtk-ai/rtk) | Terminal Token Reduction | Command output filtering (`rtk-token-killer`, archived 2026-12-01) | — |
| [nexu-io/open-design](https://github.com/nexu-io/open-design) | Design Systems & UI Craft | `ux-ui-pro-max`, anti-slop rules, design dials, tokens | [DISCOVERY-open-design-ui.md](docs/discovery/DISCOVERY-open-design-ui.md) |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | Next.js 15+ & React Performance | 70 atomic rules, eliminating waterfalls, server actions auth, `after()` | [DISCOVERY-nextjs-agent-skills.md](docs/discovery/DISCOVERY-nextjs-agent-skills.md) |
| [gohypergiant/agent-skills](https://github.com/gohypergiant/agent-skills) | React 19 Defensiveness | "NEVER Do React" catalog, React Compiler gating | [DISCOVERY-nextjs-agent-skills.md](docs/discovery/DISCOVERY-nextjs-agent-skills.md) |
| [flutter/agent-plugins](https://github.com/flutter/agent-plugins) | Flutter / Dart (Official) | Layout constraint diagnostics, task feedback loops, MCP | [DISCOVERY-flutter-skills.md](docs/discovery/DISCOVERY-flutter-skills.md) |
| [Mauriciog87/flutter-agent-skill](https://github.com/Mauriciog87/flutter-agent-skill) | Flutter Architecture & Gaming | Three-Layer MVVM, Riverpod/BLoC matrix, Flame 2D engine | [DISCOVERY-flutter-skills.md](docs/discovery/DISCOVERY-flutter-skills.md) |
| [cexll/golang-base-practices-skills](https://github.com/cexll/golang-base-practices-skills) | Enterprise Go & Microservices | 4-layer DDD layout, GORM transactions, `errgroup`, 99% coverage | [DISCOVERY-golang-skills.md](docs/discovery/DISCOVERY-golang-skills.md) |
| [davidfstr/revise-skill](https://github.com/davidfstr/revise-skill) | Revising AI-drafted code | "When NOT" boundaries, verify before delete, immediate versus deferred fixes | [DISCOVERY-cleanup-skills.md](docs/discovery/DISCOVERY-cleanup-skills.md) |
| [rohitg00/pro-workflow](https://github.com/rohitg00/pro-workflow) | AI slop and review discipline | `deslop` checklist, verified-findings review, module shape and mock rules | [DISCOVERY-cleanup-skills.md](docs/discovery/DISCOVERY-cleanup-skills.md) |
| [github/awesome-copilot](https://github.com/github/awesome-copilot) | Simplifier, test-gap and debt audits | Revert on failed tests, evidence standards, P0-P3 test gaps | [DISCOVERY-cleanup-skills.md](docs/discovery/DISCOVERY-cleanup-skills.md) |
| [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills) | Skill index | Map of further cleanup and review skills (not imported) | [DISCOVERY-cleanup-skills.md](docs/discovery/DISCOVERY-cleanup-skills.md) |
| [mfmezger/ai_agent_dotfiles](https://github.com/mfmezger/ai_agent_dotfiles) | Idiomatic Go & Footguns | "Concrete types first", caller interfaces, context propagation | [DISCOVERY-golang-skills.md](docs/discovery/DISCOVERY-golang-skills.md) |
| [gvre/skills](https://github.com/gvre/skills) | Modern Python 3.12+ | `python-developer`: project config wins, Ruff rule set, src layout, logging and security guides | [DISCOVERY-python-skills.md](docs/discovery/DISCOVERY-python-skills.md) |
| [ludo-technologies/python-best-practices](https://github.com/ludo-technologies/python-best-practices) | Python rules by impact | Error/performance rules, mocking with autospec, SQLAlchemy `lazy="raise"`, Argon2 | [DISCOVERY-python-skills.md](docs/discovery/DISCOVERY-python-skills.md) |
| [IEEE ProComm](https://procomm.ieee.org/communication-resources-for-engineers/written-reports/write-effective-reports), [GOV.UK accessible documents](https://www.gov.uk/guidance/publishing-accessible-documents), [Typst](https://typst.app/docs/changelog/0.14.0/), [veraPDF](https://docs.verapdf.org/validation/) | Professional PDF reports | `pdf-report-writing`: report outlines, executive summary, action titles, tagged PDF and QA loop | [DISCOVERY-pdf-report-skill.md](docs/discovery/DISCOVERY-pdf-report-skill.md) |
| [anthropics/skills (`frontend-design`)](https://github.com/anthropics/skills/tree/main/skills/frontend-design), [vercel-labs/agent-skills (`web-design-guidelines`)](https://github.com/vercel-labs/agent-skills), [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill), [designed-by-ai/skills](https://github.com/designed-by-ai/skills) | Mobile Web, PWA & UI/UX Audit | `mobile-design` & `ux-ui-pro-max`: `100dvh`/safe-area PWA layout, Edu PWA patterns, 7-step workflow, two-pass planning, `file:line` UI/UX audit | [DISCOVERY-mobile-ui-ux.md](docs/discovery/DISCOVERY-mobile-ui-ux.md) |
| [mattpocock/skills](https://github.com/mattpocock/skills) | Engineering Discipline & Context Engineering | Grilling Protocol (`grilling`, `/grill-me`, `/grill-with-docs`), `GLOSSARY.md` (`domain-modeling`, `/wait-what`), Two-Axis `code-review`, tracer-bullet `tasks.md`, Non-Nesting contract, `/handoff`, `/retro`, `pr`, `writing-for-agents`, `packs/` split | [mattpocock-skills.md](docs/discovery/mattpocock-skills.md) |
