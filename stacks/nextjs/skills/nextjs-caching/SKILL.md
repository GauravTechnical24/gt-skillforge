---
name: nextjs-caching
description: Use for Next.js 16 caching: Cache Components, "use cache", cacheLife and cacheTag, updateTag vs revalidateTag, Suspense and static shells, per-user data, and migrating from 14/15 implicit caching.
---

# Next.js 16 caching

Enable with `cacheComponents: true` in `next.config.ts`. Rendering is dynamic by default; you opt into caching explicitly. Verified against the Next.js 16 docs (use cache, revalidateTag, migration guide).

## Quick rules
- Cache only data that is the same for many requests; per-request or per-user work stays dynamic under `Suspense`.
- `"use cache"` goes in the data function or component (file, component or function level); it must be async, with serializable arguments and return values.
- Always write `cacheLife(...)` explicitly (default profile: stale 5 min, revalidate 15 min, no time-based expiry) and `cacheTag(...)` for anything that mutations affect.
- Never read `cookies()`, `headers()` or `searchParams` inside a cached scope (also through helpers): read outside and pass plain values as arguments; they become part of the cache key. Never pass promises of runtime data (build hangs ~54 s).
- Expected failures inside cached functions: return `{ ok: false, code }`: thrown custom errors lose their class and properties.
- Tags: `entity:id`, collection, scoped (`orders:user:42`); invalidate narrowly; <= 256 chars.
- In Server Actions use `updateTag(tag)` (immediate, read-your-writes); in handlers/webhooks use `revalidateTag(tag, "max")` (stale-while-revalidate) or `{ expire: 0 }` for immediate expiry; the one-argument `revalidateTag` is deprecated.
- Anything reading request data or uncached IO outside `Suspense` triggers a blocking-route error: add a boundary or cache it.
- Remove legacy segment configs (`dynamic`, `revalidate`, `fetchCache`, `experimental_ppr`, `runtime = "edge"`); replace `unstable_cache` with `"use cache"`.
- Runtime cache: self-hosted memory persists per instance; serverless usually only reuses prerender output; multi-instance needs `cacheHandlers` (Redis); `use cache: remote` for durable shared entries; `use cache: private` only when runtime data can't be passed as args (verify constraints).
- Per-user caching must include the user id in the key and keep cardinality bounded.
- Draft Mode bypasses caches; `React.cache` is isolated inside cache scopes.
- Verify with `next build && next start` and `NEXT_PRIVATE_DEBUG_CACHE=1`; `next dev` is not representative.
- E2E-test freshness after mutations in production mode.

## Decision table
| Data | Pattern |
|---|---|
| Public, rarely changes | `"use cache"` + `cacheLife("days"/"max")` + tag |
| Public, changes often | short `cacheLife` or dynamic in `Suspense` |
| Per user | dynamic under `Suspense`, or cached with user id arg |
| After user edit | `updateTag` in the action |
| CMS publish webhook | `revalidateTag(tag, "max")` |

## References
| File | Read when |
|---|---|
| `references/cache-components.md` | writing cached functions/components, cache keys, cacheLife profiles, runtime behaviour, debugging |
| `references/revalidation-patterns.md` | tag design, webhooks/CMS, per-user caches, lists, multi-instance, testing |
| `references/migrating-from-implicit-caching.md` | moving from fetch cache/`unstable_cache`/segment configs/PPR flags |
