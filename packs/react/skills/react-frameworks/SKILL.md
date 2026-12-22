---
name: react-frameworks
description: Use to choose or work with React frameworks besides Next.js: React Router v8 (framework mode), TanStack Start 1.0, TanStack Router, Remix lineage, SPA vs SSR.
---

# React frameworks beyond Next.js

Choose by need, then follow that tool's own docs (versions drift fast; run `npm view <pkg> version`).

| Need | Pick |
|---|---|
| Pure SPA, simple hosting | Vite + React + TanStack Router or React Router (data mode) |
| Full-stack with loaders/actions, web-standard APIs | **React Router v8** framework mode (Remix lineage) |
| Full-stack with end-to-end type safety, server functions | **TanStack Start 1.0** (stable 2026-10-13; needs Vite 8; built on TanStack Router) |
| Server Components, largest ecosystem, Vercel-style features | Next.js (`nextjs` skill) |

- **React Router v8 (2026-06-17):** `react-router-dom` is gone: import from `react-router` and `react-router/dom`. Adopt v7 future flags before upgrading; RSC framework mode is still marked unstable.
- **TanStack Start:** typed server functions with validators, file-based routes, SSR/streaming; pin Start and Router versions together; a reflected-XSS CVE was fixed in Sept 2026: stay on the latest patch.
- Whatever the framework: validate and authorize in server functions/actions, keep secrets server-side, treat `VITE_*`/public env as public, add error boundaries, set caching headers deliberately, add a Playwright smoke test for the main journey.
- Migration between frameworks: move data loading and routing last; keep components framework-agnostic.
