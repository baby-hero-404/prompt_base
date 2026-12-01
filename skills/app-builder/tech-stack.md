# Tech Stack Selection

> Default and alternative technology choices for web applications. Checked 2026-12-01; confirm current majors (`npm view <pkg> version`) before scaffolding.

## Default Stack (Web App)

```yaml
Frontend:
  framework: Next.js 16
  language: TypeScript 6.0 (TypeScript 7, the native compiler, has no compiler API until 7.1, so Next.js and typescript-eslint break on it)
  styling: Tailwind CSS v4
  state: React 19 Actions / Server Components
  bundler: Turbopack (default for dev and build)

Backend:
  runtime: Node.js 26 LTS (24 LTS also supported)
  framework: Next.js API Routes / Hono (for Edge)
  validation: Zod / TypeBox

Database:
  primary: PostgreSQL
  orm: Drizzle / Prisma 7 (no Rust engine; driver adapters)
  hosting: Supabase / Neon

Auth:
  provider: Better Auth / Clerk (Auth.js is now maintained by Better Auth; keep it only in existing apps)

Monorepo:
  tool: Turborepo 2
```

## Alternative Options

| Need | Default | Alternative |
|------|---------|-------------|
| Real-time | - | Supabase Realtime, Socket.io |
| File storage | - | Cloudinary, S3 |
| Payment | Stripe | LemonSqueezy, Paddle |
| Email | - | Resend, SendGrid |
| Search | - | Algolia, Typesense |
