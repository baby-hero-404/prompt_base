# Build Pipeline

> The order App Builder works in. Skills carry the domain knowledge; subagents are optional helpers for isolation and parallel work, not personas.

## Phases

| Phase | Work | Load | Gate |
|-------|------|------|------|
| 0 | Clarify: type, core features, users, constraints | `brainstorm` if the idea is still open | 3+ answers, or defaults stated |
| 1 | Plan: stack, structure, task graph | `openspec-authoring`, `tech-stack.md`, `scaffolding.md` | OpenSpec set exists in `docs/openspecs/<task>/` and the user agreed |
| 2 | Data: schema, migrations, seed | `database-design` | Schema reviewed |
| 3 | Server: routes, actions, validation, auth | `api-patterns`, the stack skill (`nextjs-best-practices`, `nodejs-best-practices`, `python-best-practices`, `golang-best-practices`) | Handlers tested |
| 4 | UI: pages, components, states | `react-patterns` / `nextjs-best-practices` / `mobile-design`, `ux-ui-pro-max` | Main flows render |
| 5 | Quality: tests, security, lint | `testing-patterns`, `vulnerability-scanner`, `lint-and-validate` | All pass |
| 6 | Finish | `verification-before-completion`, `code-review` | Verified, diff reviewed |

## Delegating (optional)

Delegate only when it saves context or time, and only where the tool supports subagents:

| Need | Claude Code | Others |
|------|-------------|--------|
| Read a large codebase or docs and report back | `Explore` subagent | Do it inline |
| Draft the plan without polluting the main context | `Plan` subagent | Do it inline |
| Independent slices after the plan (e.g. two separate services) | `general-purpose` subagents in parallel | Sequential |

Give each subagent the plan path, the exact slice, the files it may touch and how to verify. Integrate and verify in the main session.
