---
name: nextjs-deploy-seo
description: Use when deploying or tuning a Next.js 16 app: caching and revalidation, metadata/SEO, images, fonts, env vars, self-hosting vs Vercel, standalone output, security headers and monitoring.
---
# Next.js deployment, caching and SEO

## Caching model (Next.js 16)
Next 16 centers on **Cache Components**: rendering is dynamic by default and you opt into caching explicitly (cache directives/APIs described in the official docs for your exact minor). Read the current caching guide before changing cache behavior; do not rely on Next 14/15 implicit-cache knowledge. Rules of thumb:
- Cache stable, shared data; keep per-user data dynamic and never cache it in a shared cache.
- Revalidate on writes: invalidate by tag/path from Server Actions after mutations.
- Request-time APIs (`cookies()`, `headers()`, `params`, `searchParams`) are async: `await` them, and they make a segment dynamic.
- Verify behavior with `next build` output and by reloading in production mode (`next start`), not only `next dev`.

## Metadata and SEO
- Export `metadata` / `generateMetadata` per route (title template, description, canonical, Open Graph, Twitter, `robots`), `app/sitemap.ts`, `app/robots.ts`, `opengraph-image`. One `h1` per page; real links via `<Link>`; correct `notFound()` 404s and `redirect()`s; JSON-LD in a `<script type="application/ld+json">`.
- Don't let preview/staging be indexed (`robots` noindex there, auth in front).

## Assets
`next/image` with explicit `width`/`height` or `fill` + `sizes`, `priority` only for the LCP image, remote hosts allow-listed (`images.remotePatterns`); `next/font` self-hosts fonts and removes layout shift; avoid large client bundles: keep `"use client"` at leaves, dynamic import heavy widgets, inspect with the bundle analyzer.

## Environment and secrets
- `NEXT_PUBLIC_*` is inlined into the browser bundle and is **public**. Server secrets only in server-only modules (`import "server-only"`). Validate env at startup (zod). Separate values per environment; never commit `.env*` with secrets.

## Security
Authenticate and authorize inside every Server Action, route handler and data-access function (not just in the proxy/layout); validate input with a schema; CSRF-safe actions (built-in Origin checks) but keep sensitive actions behind auth; security headers via `next.config` `headers()` (CSP with nonces if feasible, HSTS, `X-Content-Type-Options`, frame-ancestors); rate limit auth routes; keep Next/React patched (security advisories are frequent).

## Deploy options
- **Vercel**: zero-config; set env vars per environment, preview deployments protected, regions near the database.
- **Self-host**: `output: "standalone"` and a multi-stage Docker image (non-root, copy `.next/standalone`, `static`, `public`), run `node server.js` behind a reverse proxy/CDN; set `HOSTNAME`/`PORT`; shared cache handler (Redis) when running multiple instances; health endpoint; graceful shutdown.
- **Static export** (`output: "export"`) only if no server features are needed.
- Database connections from serverless need pooling (pgbouncer/serverless driver).

## Observability
`instrumentation.ts` with OpenTelemetry, error tracking (Sentry), Web Vitals reporting (`useReportWebVitals`), structured server logs without PII.

## Release checklist
`npm run lint && npx tsc --noEmit && npm test && npm run build` · check route table for unexpected dynamic/static · env vars set in the target · images/fonts/metadata verified · rollback plan.
