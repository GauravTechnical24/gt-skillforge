---
name: react-frameworks
description: Use to choose or work with React frameworks besides Next.js: React Router v8 framework mode, TanStack Start 1.0 and Router, Vite SPAs, SPA vs SSR, routing, auth guards and hosting.
---

# React frameworks beyond Next.js

Choose by need, then follow that tool's own docs (versions drift fast; run `npm view <pkg> version`).

## Choose
| Need | Pick |
|---|---|
| Internal/login-only app, static hosting | Vite SPA + TanStack Router or React Router data mode |
| Full-stack loaders/actions, web-standard forms | React Router v8 framework mode |
| End-to-end typed routes/search params + server functions | TanStack Start 1.0 (needs Vite 8) |
| Server Components, biggest ecosystem | Next.js |
| Public SEO pages | SSR/prerender framework, not a CSR-only SPA |

## Quick rules
- React Router v8: `react-router-dom` is gone (import from `react-router`, DOM APIs from `react-router/dom`); adopt the v7 `future.v8_*` flags first, then delete them; needs Node 22.22+ and React 19.2.7+; RSC mode is unstable (verify).
- TanStack Start/Router/Query versions are pinned together; stay on the latest patch (reflected-XSS CVE fixed Sept 2026); server functions use a validator and middleware; verify API names (`validator` vs `inputValidator`) against the installed version.
- Every loader/action/server function validates input, authenticates and authorizes per resource: route guards are UX, not data boundaries.
- Server-only code in `.server` modules; only `VITE_*` variables reach the client and are public.
- Typed search params (schema with defaults) for filters/pagination; loaders declare their dependencies.
- Per-route error and pending UI; route-level code splitting; prefetch on intent.
- SPA hosting: hashed assets `immutable`, `index.html` `no-cache`, history fallback rewrite, handle chunk-load errors with a one-time reload.
- Cookie sessions (httpOnly, Secure, SameSite) beat tokens in `localStorage`; validate `next` redirect params.
- CDN/cache rules must account for framework data URLs (React Router v8 changed `.data` URLs).
- CI: lint, types, unit, build, Playwright on the built app, error tracking with source maps.
- Migrating frameworks: keep components framework-agnostic, move data loading and routing last.

## References
| File | Read when |
|---|---|
| `references/react-router-v8.md` | React Router v8 routes, loaders/actions, middleware, upgrade from v7, deploy |
| `references/tanstack-start.md` | TanStack Start/Router routes, search params, server functions, auth, deploy |
| `references/spa-architecture-deploy.md` | Vite SPA structure, SPA vs SSR, auth, hosting headers, CI, observability |
