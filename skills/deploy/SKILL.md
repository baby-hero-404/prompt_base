---
name: deploy
description: "Use when the user runs /deploy for a production deployment with pre-flight checks, backup, verification and rollback. Only on explicit request."
disable-model-invocation: true
---

# /deploy - Production Deployment Procedure

$ARGUMENTS

---

## 5-Phase Deployment Safety

0. **Confirm first**: state the target environment, the version or commit, and the rollback plan, then wait for the user's explicit go-ahead. Never deploy on an inferred yes.
1. **Prepare**: the project's own build, lint and test commands pass (for example `make verify`, or `npm run build` and `npm run lint`).
2. **Backup**: Backup production database / state before deployment.
3. **Deploy**: Push to target platform (Vercel/Railway/VPS).
4. **Verify**: Check health check endpoints and inspect server logs.
5. **Confirm/Rollback**: Rollback immediately if errors occur; confirm if healthy.
