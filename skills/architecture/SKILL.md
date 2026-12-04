---
name: architecture
description: "Use when analyzing system design, evaluating trade-offs, making architectural decisions, or documenting ADRs. Triggers on architecture, system design, adr."
allowed-tools: Read, Glob, Grep
reviewed: 2026-12-04
---

# Architecture Decision Framework

> "Requirements drive architecture. Trade-offs inform decisions. ADRs capture rationale."

## 🎯 Selective Reading Rule

**Read ONLY files relevant to the request!** Check the content map, find what you need.

| File | Description | When to Read |
|------|-------------|--------------|
| `context-discovery.md` | Questions to ask, project classification | Starting architecture design |
| `trade-off-analysis.md` | ADR templates, trade-off framework | Documenting decisions |
| `pattern-selection.md` | Decision trees, anti-patterns | Choosing patterns |
| `examples.md` | MVP, SaaS, Enterprise examples | Reference implementations |
| `patterns-reference.md` | Quick lookup for patterns | Pattern comparison |

---

## 🔗 Related Skills

| Skill | Use For |
|-------|---------|
| `@[skills/architecture-audit]` | Checking existing code against its boundaries and layering |
| Database schema design | Use `patterns-reference.md`. <!-- contract:ignore -->If `pack-backend` is installed, see `packs/pack-backend/skills/database-design`.<!-- /contract:ignore --> |
| API design patterns | Use `patterns-reference.md`. <!-- contract:ignore -->If `pack-backend` is installed, see `packs/pack-backend/skills/api-patterns`.<!-- /contract:ignore --> |
| `skills/deployment-procedures` | Deployment architecture |

---

## Core Principle & Deep Module Design

**"Simplicity is the ultimate sophistication."**

- **Build deep modules (Ousterhout):** Maximize internal capability hidden behind a small, intuitive interface (high capability-to-interface ratio). Reject shallow pass-through wrappers whose signature is nearly as complex as their body.
- **Information hiding:** Encapsulate storage formats, retry mechanics, and protocol details behind clean seam boundaries so callers do not leak internal assumptions.
- **Start simple:** Add patterns and indirection only when proven necessary; removing complexity is far harder than adding it.

---

## Validation Checklist

Before finalizing architecture:

- [ ] Requirements clearly understood
- [ ] Constraints identified
- [ ] Each decision has trade-off analysis
- [ ] Simpler alternatives considered
- [ ] ADRs written for significant decisions
- [ ] Team expertise matches chosen patterns
