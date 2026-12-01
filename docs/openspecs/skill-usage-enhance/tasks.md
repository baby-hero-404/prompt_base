# Tasks: act on the 2026-12-01 skill usage report

- [x] T0: Read report; investigate `context-management` (removed in `7f361dd`, no restore); audit 45 skills (specs §3)
- [x] T1: Tests for U1–U3 (success and failure paths): 25/25 pass
- [x] T2: `scripts/skill_usage.py`: unknown-name status, "held up only by unused agents" (none qualify today)
- [x] T3: Archive `documentation-templates`, `geo-fundamentals`, agent `debugger`, then `systematic-debugging`; ARCHITECTURE.md and PROFILE.md counts updated
- [x] T4: Fix broken link in `ux-ui-pro-max`
- [x] T5: `make registry`, `memory_stale.py --update`, `make verify` (exit 0), report regenerated
- [x] T6: Outdated-content fixes from specs §3 (user approved all), checked 2026-12-01 against nodejs.org releases, npm and pub.dev latest versions, Next.js 16 release notes, TypeScript 7 announcement, Prisma 7, Better Auth, caniuse (WebGPU), PlanetScale and React Native changelogs. Also found during the pass: `nextjs-best-practices` lacked Next 16 changes (`proxy.ts`, `revalidateTag(tag, profile)`, `updateTag`, `next lint` removed); WebGPU browser table was wrong (Safari 26, Firefox 141 on Windows); PlanetScale "no foreign keys" was outdated; TypeScript 7 breaks Next.js, so the default stack stays on TypeScript 6.0. `make verify` exit 0
- [ ] T7: `make install` (user)
