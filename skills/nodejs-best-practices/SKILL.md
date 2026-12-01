---
name: nodejs-best-practices
description: "Use when writing Node.js server code, selecting backend frameworks, or implementing async patterns and security. Triggers on node.js, express, backend."
allowed-tools: Read, Write, Edit, Glob, Grep
---

# Node.js Best Practices

> Principles and decision-making for Node.js development (checked 2026-12-01: Node.js 26 is the latest LTS, 22 and 24 are still LTS).
> **Learn to THINK, not memorize code patterns.**

---

## ⚠️ How to Use This Skill

This skill teaches **decision-making principles**, not fixed code to copy.

- ASK user for preferences when unclear
- Choose framework/pattern based on CONTEXT
- Don't default to same solution every time

---

## 1. Framework Selection

### Decision Tree

```
What are you building?
│
├── Edge/Serverless (Cloudflare, Vercel)
│   └── Hono (zero-dependency, ultra-fast cold starts)
│
├── High Performance API
│   └── Fastify (2-3x faster than Express)
│
├── Enterprise/Team familiarity
│   └── NestJS (structured, DI, decorators)
│
├── Stable/Maximum ecosystem
│   └── Express 5 (mature, most middleware, async errors handled)
│
└── Full-stack with frontend
    └── Next.js API Routes or tRPC
```

### Comparison Principles

| Factor | Hono | Fastify | Express |
|--------|------|---------|---------|
| **Best for** | Edge, serverless | Performance | Existing apps, ecosystem, learning |
| **Cold start** | Fastest | Fast | Moderate |
| **Ecosystem** | Growing | Good | Largest |
| **TypeScript** | Native | Excellent | Good |
| **Learning curve** | Low | Medium | Low |

### Selection Questions to Ask:
1. What's the deployment target?
2. Is cold start time critical?
3. Does team have existing experience?
4. Is there legacy code to maintain?

---

## 2. Runtime Considerations

### Native TypeScript

```
Node.js 22.18+ / 24+: type stripping on by default (no flag)
├── Run .ts files directly: `node app.ts`
├── Erasable syntax only (no enums, parameter properties): set `erasableSyntaxOnly`
├── No type checking: still run `tsc --noEmit` in CI
└── Consider for: scripts, simple APIs
```

### Module System Decision

```
ESM (import/export)
├── Modern standard
├── Better tree-shaking
├── Async module loading
└── Use for: new projects

CommonJS (require)
├── Legacy compatibility
├── Can `require()` ESM since Node.js 22.12
└── Use for: existing codebases, some edge cases
```

### Runtime Selection

| Runtime | Best For |
|---------|----------|
| **Node.js** | General purpose, largest ecosystem |
| **Bun** | Performance, built-in bundler |
| **Deno** | Security-first, built-in TypeScript |

---

## 3. Architecture Principles

### Layered Structure Concept

```
Request Flow:
│
├── Controller/Route Layer
│   ├── Handles HTTP specifics
│   ├── Input validation at boundary
│   └── Calls service layer
│
├── Service Layer
│   ├── Business logic
│   ├── Framework-agnostic
│   └── Calls repository layer
│
└── Repository Layer
    ├── Data access only
    ├── Database queries
    └── ORM interactions
```

### Why This Matters:
- **Testability**: Mock layers independently
- **Flexibility**: Swap database without touching business logic
- **Clarity**: Each layer has single responsibility


## Extended References
For less-frequently-needed detail, see [`references/extended-reference.md`](references/extended-reference.md):
- When to Simplify:
- 4. Error Handling Principles
- Centralized Error Handling
- Error Response Philosophy
- Status Code Selection
- 5. Async Patterns Principles
- When to Use Each
- Event Loop Awareness
- Avoiding Event Loop Blocking
- 6. Validation Principles
- Validate at Boundaries
- Validation Library Selection
- Validation Philosophy
- 7. Security Principles
- Security Checklist (Not Code)
- Security Mindset
- 8. Testing Principles
- Test Strategy Selection
- What to Test (Priorities)
- Built-in Test Runner (`node --test`, stable)
- 10. Anti-Patterns to Avoid
- ❌ DON'T:
- ✅ DO:
- 11. Decision Checklist
