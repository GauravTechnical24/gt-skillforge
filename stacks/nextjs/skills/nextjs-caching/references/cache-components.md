# Cache Components: `"use cache"`, cacheLife, cacheTag
Read when: enabling Cache Components, deciding what to cache, writing cached functions/components, debugging "blocking route" errors or stale data.
Targets: Next.js 16.x, verified against nextjs.org/docs/app/api-reference/directives/use-cache (lastUpdated 2026-12-04). Enable with `cacheComponents: true` in `next.config.ts`.

## Model
- Rendering is **dynamic by default**. A route prerenders a **static shell** from everything that doesn't need request-time data (plus cached output); request-time work streams in under `Suspense`.
- You opt into caching with the `"use cache"` directive on a file, component or async function. The directive output is stored (in-memory handler by default) and reused for the same inputs.
- Cached scope = isolated: no `cookies()`, `headers()`, `searchParams` inside (also via helpers it calls); `React.cache` is isolated inside it; thrown errors are serialized (custom error classes/props lost): return `{ ok: false, code }` for expected failures.

## Where each kind of work goes
| Kind | Pattern |
|---|---|
| Same for all users, changes rarely | `"use cache"` + `cacheLife("days"/"max")` + `cacheTag` |
| Same for all users, changes often | `"use cache"` + short `cacheLife("minutes")` or leave dynamic under `Suspense` |
| Depends on cookies/headers/session | read outside, pass values as **arguments**, or keep dynamic under `Suspense` |
| Per-user but cacheable (compliance/can't refactor) | `"use cache: private"` (verify constraints in docs) |
| Needs durable shared cache across instances/serverless | `"use cache: remote"` + a cache handler (Redis/KV; platform fees, extra roundtrip) |
| Mutation result needs immediate freshness | invalidate with `updateTag` in the action |

## Cached function and component
```ts
// lib/products.ts
import { cacheLife, cacheTag } from "next/cache";
export async function getProduct(id: string) {
  "use cache";
  cacheLife("hours");
  cacheTag("products", `product:${id}`);
  return db.products.findUnique({ where: { id } });        // return plain serializable data
}
```
```tsx
// app/products/[id]/page.tsx
import { Suspense } from "react";
export default async function Page({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const product = await getProduct(id);                    // cached: part of the static shell if params known/prerendered
  return (<>
    <ProductView product={product} />
    <Suspense fallback={<PriceSkeleton />}><PersonalPrice productId={id} /></Suspense>   {/* dynamic, per user */}
  </>);
}
async function PersonalPrice({ productId }: { productId: string }) {
  const session = (await cookies()).get("session")?.value;          // runtime data, outside any cache scope
  return <Price value={await priceFor(productId, session)} />;
}
```
Passing runtime values into a cached function: `getRecs(userId)` where `userId` was read outside; they become part of the cache key.

## Cache key (what makes entries distinct)
Function id + serialized arguments (and captured closure variables) + implementation hash + env vars read at runtime. Different args => different entries; changing the code or upgrading Next invalidates entries. Arguments must be serializable (primitives, plain objects/arrays, Date/Map/Set/typed arrays); class instances, functions, URL are not (except pass-through `children`/actions you don't introspect).

## cacheLife
```ts
cacheLife("minutes");                                   // built-in profiles: seconds, minutes, hours, days, weeks, max (verify exact list/values in cacheLife docs)
cacheLife({ stale: 60, revalidate: 300, expire: 3600 }); // inline
```
- `stale`: client-side reuse time (router enforces >= 30 s minimum on the client); `revalidate`: after this, next request serves stale and refreshes in background; `expire`: hard max age.
- Default profile when omitted: stale 5 min, revalidate 15 min, never expires by time: **always write `cacheLife` explicitly** so behaviour is visible at the call site.
- Define custom profiles in `next.config.ts` (`cacheLife: { editorial: { stale: 600, revalidate: 3600, expire: 86400 } }`) and use `cacheLife("editorial")`.
- Nested caches: an inner short-lived cache inside an outer one without explicit `cacheLife` can fail the prerender build (nested short-lived caches rule): set lifetimes explicitly on both.
- Very short lifetimes can leave a "hole" in the static shell that resolves at request time.

## cacheTag and invalidation
`cacheTag("a", "b")` (tags <= 256 chars, case-sensitive). Invalidate with `updateTag("a")` (Server Actions only; immediate) or `revalidateTag("a", "max")` (stale-while-revalidate; Server Actions and Route Handlers) or `revalidatePath("/x")`. In webhooks: `revalidateTag(tag, { expire: 0 })` when you must expire immediately outside an action.

## File-level and route-level caching
`"use cache"` at top of a file caches every exported async function; at top of `page.tsx`/`layout.tsx` caches that segment (each segment independently; slots/`children` pass through). All exports must be async (including `generateMetadata`, `generateStaticParams` in such files). Exports from a file-level directive can be imported by Client Components but run on the server; non-function exports are dropped.

## Runtime behaviour by environment
| Host | Runtime cache entries |
|---|---|
| Self-hosted Node/Docker | in-memory LRU persists across requests (`cacheMaxMemorySize`); per instance |
| Serverless | in-memory usually not reused across invocations; build-time (prerender) results are reused |
| Multiple instances | tag invalidation needs coordination: custom `cacheHandlers` (Redis) |
Prerender-time results are reused by all requests until revalidated. Verify with `next build && next start`, and `NEXT_PRIVATE_DEBUG_CACHE=1` for verbose cache logs.

## Draft Mode
Cached functions re-execute every request and don't store results when Draft Mode is enabled; `draftMode().isEnabled` is readable inside a cache scope.

## Debugging checklist
| Symptom | Likely cause | Fix |
|---|---|---|
| Build error "blocking route"/uncached data outside Suspense | request-time work in the static shell | wrap in `Suspense` or cache it |
| Build hangs ~54 s then times out | passing a runtime promise (`cookies()`, `params`) into a cached function | `await` outside, pass plain values |
| `next-request-in-use-cache` error | `cookies()`/`headers()` inside cache scope (or helper) | read outside, pass as args |
| Data never updates | no tag/`updateTag` after write; long `cacheLife` | tag + invalidate in the action |
| Works in `next dev`, stale in prod | dev doesn't mirror caching | test with `next start` |
| Different users see same data | user-specific data cached with shared key | include user id arg or don't cache |
| Cache misses constantly on serverless | in-memory handler | `use cache: remote` or accept prerender-only caching |

## Checklist
- [ ] `cacheComponents: true`; every `"use cache"` has explicit `cacheLife` and meaningful tags
- [ ] No runtime API inside cached scopes; user data passed as args or kept dynamic
- [ ] Slow/personal parts wrapped in `Suspense` with size-matched fallbacks
- [ ] Mutations invalidate exact tags; verified in production mode
- [ ] Multi-instance deployments have a shared cache handler strategy
