---
name: nuxt-app
description: Nuxt 4 full-stack template. Vue 3, Pinia, Tailwind, Prisma.
---

# Nuxt 4 Full-Stack Template

## Tech Stack

| Component | Technology |
|-----------|------------|
| Framework | Nuxt 4 (app code under `app/`) |
| Language | TypeScript |
| UI | Vue 3 (Composition API) |
| State | Pinia |
| Database | PostgreSQL + Prisma |
| Styling | Tailwind CSS |
| Validation | Zod |

---

## Directory Structure

```
project-name/
├── prisma/
│   └── schema.prisma
├── server/               # stays at the root in Nuxt 4
│   ├── api/
│   │   └── [resource]/
│   │       └── index.ts
│   └── utils/
│       └── db.ts         # Prisma client (driver adapter)
├── app/                  # Nuxt 4 srcDir
│   ├── composables/
│   │   └── useAuth.ts
│   ├── stores/
│   │   └── user.ts       # Pinia store
│   ├── components/
│   │   └── ui/
│   ├── pages/
│   │   ├── index.vue
│   │   └── [...slug].vue
│   ├── layouts/
│   │   └── default.vue
│   └── assets/
│       └── css/
│           └── main.css
├── .env.example
├── nuxt.config.ts
└── package.json
```

---

## Key Concepts

| Concept | Description |
|---------|-------------|
| Auto-imports | Components, composables, utils |
| File-based routing | pages/ → routes |
| Server Routes | server/api/ → API endpoints |
| Composables | Reusable reactive logic |
| Pinia | State management |

---

## Environment Variables

| Variable | Purpose |
|----------|---------|
| DATABASE_URL | Prisma connection |
| NUXT_PUBLIC_APP_URL | Public URL |

---

## Setup Steps

1. `npm create nuxt@latest {{name}}`
2. `cd {{name}}`
3. `npm install @pinia/nuxt pinia @prisma/client @prisma/adapter-pg prisma zod`
4. `npm install tailwindcss @tailwindcss/vite` (Tailwind v4)
5. In `nuxt.config.ts`:
   ```ts
   modules: ['@pinia/nuxt'],
   vite: { plugins: [tailwindcss()] },
   css: ['~/assets/css/main.css'],
   ```
6. `npx prisma init` (Prisma 7: `prisma.config.ts`, client needs the `PrismaPg` adapter)
7. Configure schema
8. `npx prisma db push`
9. `npm run dev`

---

## Best Practices

- Use `<script setup>` for components
- Composables for reusable logic
- Pinia stores in `app/stores/`
- Server routes for API logic
- Auto-import for clean code
- TypeScript for type safety
- Vue patterns: Composition API, `<script setup>`, typed props and emits
