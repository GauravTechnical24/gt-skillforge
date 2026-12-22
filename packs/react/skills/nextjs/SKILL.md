---
name: nextjs
description: Use for Next.js 16 App Router: routing, Server/Client Components, Cache Components, data fetching, Server Actions, route handlers, auth, deployment, upgrades.
---

# Next.js 16 (App Router)

Version facts, upgrade steps and security notes: `references/versions.md` (16.5 on 2026-12-02; Node ≥20.9, prefer Node 24/26 LTS).

- **Routing:** `app/` folders; `layout.tsx` persists, `page.tsx` renders, `loading.tsx`/`error.tsx`/`not-found.tsx` per segment; route groups `(group)`; **`params` and `searchParams` are async** (`await props.params`).
- **Server first:** components are Server Components by default; `"use client"` only at interactive leaves; keep secrets and DB access in server-only modules (`import "server-only"`).
- **Caching (16):** explicit model with **Cache Components**: opt in, then mark cached work with `"use cache"` and control lifetime/tags (`cacheLife`, `cacheTag`, `revalidateTag`/`updateTag`); uncached work streams inside `Suspense`. Do not assume the old implicit fetch cache.
- **Mutations:** Server Actions (`"use server"`) for forms; **validate input and re-check authorization inside every action** (they are public endpoints); revalidate after writes; return typed results.
- **Route Handlers** (`app/api/**/route.ts`) for webhooks/public APIs; verify signatures; set cache and CORS deliberately.
- **Request interception:** Next 16 deprecates `middleware.ts` in favor of the `proxy` convention: check the upgrade guide before adding new interception logic; keep it thin and never use it as the only auth check.
- **Bundler:** Turbopack is the default for dev and build.
- **Images/fonts/metadata:** `next/image` (configure `images.remotePatterns`, `domains` is deprecated), `next/font`, the Metadata API; set `generateMetadata` per page.
- **Auth:** session cookies (httpOnly, Secure, SameSite) via a maintained library (Auth.js/Better Auth/provider SDK); verify the session in server components/actions and in the data-access layer.
- **Env:** `NEXT_PUBLIC_*` is public; everything else server-only.
- **Upgrade:** `npx next@canary upgrade --agent=latest` or `npx @next/codemod@canary upgrade latest`; run build + tests. Dedicated agent skills for Cache Components migration exist (see versions file).
- **Deploy:** Node server, Docker, or platform adapters (Adapters API, 16.2+); set `output` and caching headers consciously.
