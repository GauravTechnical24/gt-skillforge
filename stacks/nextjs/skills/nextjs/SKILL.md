---
name: nextjs
description: Use for Next.js 16 App Router: routing and layouts, Server/Client Components, async params, Server Actions, route handlers, proxy.ts, config and upgrading from 14/15.
---

# Next.js 16 (App Router)

Version facts and dates: `references/versions.md` (16.5 on 2026-12-02; Node >= 20.9, prefer Node 24/26 LTS).

## Quick rules
- `params`, `searchParams`, `cookies()`, `headers()`, `draftMode()` are async: always `await`.
- Server Components by default; `"use client"` only on interactive leaves; secrets and DB access in modules starting with `import "server-only"`; pass DTOs, never full rows, across the boundary.
- Per segment: `loading.tsx`, `error.tsx` (client), `not-found.tsx`; root `global-error.tsx`; every parallel slot has `default.tsx`; `notFound()` gives real 404s.
- Mutations via Server Actions: each action authenticates, authorizes the specific resource, validates with a schema, returns expected errors as state, invalidates exact tags, and calls `redirect()` outside try/catch.
- Route Handlers for webhooks and public/mobile APIs: verify signatures on the raw body, uniform JSON errors, explicit cache headers, CORS allowlist.
- `proxy.ts` replaces `middleware.ts` (export `proxy`): thin, optimistic redirects/rewrites/headers only; never the sole auth check; no data fetching or caching directives there.
- Caching is explicit with Cache Components (`cacheComponents: true`, `"use cache"`, `cacheLife`, `cacheTag`): see nextjs-caching. Verify behaviour with `next build && next start`, not `next dev`.
- `revalidateTag(tag, "max")` needs the profile argument; `updateTag(tag)` only in Server Actions.
- Wrap request-time or uncached work in `Suspense` with size-matched fallbacks; start independent fetches in parallel.
- Turbopack is the default bundler; `images.remotePatterns` (not `domains`); `next/font`; metadata via the Metadata API (see nextjs-deploy-seo).
- Run ESLint directly (`next lint` is gone: verify), `npx tsc --noEmit`, `next build` in CI.
- Auth and sessions: nextjs-auth. Tests: nextjs-testing. Tracing/errors/vitals: nextjs-observability.
- Upgrade with `npx @next/codemod@canary upgrade latest` on a clean branch, then adopt Cache Components and the React Compiler in separate PRs.
- Stay on the latest patch of your minor: security advisories are frequent.

## Decision table
| Need | Use |
|---|---|
| Form submit from your UI | Server Action |
| Webhook / third-party / mobile client | Route Handler |
| Redirect by cookie presence, rewrite, header | `proxy.ts` |
| Static redirect/rewrite/header | `next.config.ts` |
| Share data across components in a request | cached function or `React.cache` |

## References
| File | Read when |
|---|---|
| `references/app-router-structure.md` | project layout, file conventions, async params, navigation, parallel/intercepting routes, config |
| `references/server-actions-mutations.md` | writing/securing actions, forms, revalidation, optimistic UI, uploads |
| `references/route-handlers-proxy.md` | handlers, webhooks, proxy.ts migration, CSP nonce, CORS, rate limiting |
| `references/upgrade-to-16.md` | upgrading from 14/15, breaking changes, codemods, verification |
| `references/versions.md` | release dates, security process, doc links |
