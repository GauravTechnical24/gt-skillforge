# Migrating from Next.js 14/15 caching to Cache Components
Read when: an app uses `fetch` cache options, `unstable_cache`, route segment configs (`dynamic`, `revalidate`, `fetchCache`), PPR flags, or legacy ISR and must move to Next.js 16 Cache Components.
Targets: Next.js 16.x. Mapping follows the official migration guide ("migrating to cache components"; verify the latest wording at nextjs.org/docs/app/guides/migrating-to-cache-components).

## Old -> new mapping
| Old (14/15) | New (16 with `cacheComponents: true`) |
|---|---|
| `export const dynamic = "force-dynamic"` | delete (dynamic is default); wrap runtime parts in `Suspense` |
| `export const dynamic = "force-static"` | delete; add `"use cache"` + `cacheLife("max")` near data access |
| `export const revalidate = 60` | `"use cache"` + `cacheLife({ revalidate: 60, ... })` or `cacheLife("minutes")` |
| `export const fetchCache = ...` | delete |
| `export const experimental_ppr = true` / `experimental.ppr` / `dynamicIO` | delete; `cacheComponents: true` |
| `export const runtime = "edge"` | unsupported: Node runtime (use proxy for edge-like logic) |
| `unstable_cache(fn, keys, { tags, revalidate })` | function with `"use cache"`, `cacheTag`, `cacheLife` |
| `fetch(url, { next: { revalidate, tags } })` | still tags data; prefer wrapping the data function in `"use cache"` for explicit lifetime (verify interplay) |
| `fetch(url, { cache: "force-cache" })` | wrap in `"use cache"` |
| `revalidateTag(tag)` | `revalidateTag(tag, "max")`; in Server Actions prefer `updateTag(tag)` |
| `unstable_cacheLife`/`unstable_cacheTag` | `cacheLife`/`cacheTag` |
| `generateStaticParams` + `dynamicParams=false` | keep `generateStaticParams`; unknown params render on demand (verify `dynamicParams` semantics) |

## Step-by-step
```bash
git switch -c cache-components
# next.config.ts
const nextConfig: NextConfig = { cacheComponents: true };
npm run build        # read each error; fix one route at a time
```
1. **Inventory**: grep for `unstable_cache`, `export const (dynamic|revalidate|fetchCache|runtime|experimental_ppr)`, `cache: "force-cache"`, `next: { revalidate`, `revalidatePath|revalidateTag`.
2. **Classify each data read**: shared & stable -> cache; per-user/request -> dynamic in `Suspense`; mixed -> split component.
3. **Convert data functions** (put the directive in the data function, not the page):
```ts
// before
export const getPosts = unstable_cache(async () => db.posts.findMany(), ["posts"], { tags: ["posts"], revalidate: 3600 });
// after
export async function getPosts() { "use cache"; cacheLife("hours"); cacheTag("posts"); return db.posts.findMany(); }
```
4. **Move runtime access** out of cached code:
```tsx
// before: cookie read inside data layer
// after
async function Account() { const id = (await cookies()).get("uid")?.value; return <Orders orders={await getOrders(id!)} />; } // getOrders = cached with id as arg (or dynamic)
```
5. **Add Suspense** around dynamic subtrees (skeletons sized like final UI). Put a boundary above anything that reads `cookies()`, `headers()`, `searchParams`, `connection()`, or uncached IO.
6. **Mutations**: Server Actions call `updateTag`; webhooks call `revalidateTag(tag, "max")`; remove `revalidatePath` where tags cover it.
7. **Clean config**: remove segment config exports, `experimental.ppr`, `dynamicIO`, edge runtime exports.
8. **Verify** in production mode: `next build && next start`; inspect route table, test each page logged-out/logged-in, mutate and re-read.

## Behaviour differences to re-test
- Fetches previously cached by default in 14 are not cached now (since 15): confirm intended freshness.
- GET Route Handlers are not cached by default; add `"use cache"` helpers for shared data.
- Router client cache: `staleTimes` experiments in 15 are superseded by `cacheLife.stale` (client min 30 s).
- Layouts and shared data fetched in several components: dedupe with `"use cache"` or `React.cache` (outside cache scopes).
- Build failures instead of silent dynamic fallbacks: good, treat as TODO list.

## Staged rollout option
Stay on 16 without `cacheComponents` first (legacy model continues): ship the upgrade, then enable Cache Components per PR with feature branch previews. Don't mix both mental models in one route.

## Rollback safety
Keep the migration in a single PR per area; feature flag by environment (`cacheComponents` is build-time: use preview deployments); keep tests asserting freshness after mutations (E2E) before and after.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Whole page became dynamic | runtime read at top without Suspense | push reads into leaf under Suspense |
| Everything cached forever | omitted `cacheLife` (default never expires by time) | set explicit lifetimes |
| User A sees user B's data | cached function reads session internally (not possible) or id omitted from args | pass user id arg or don't cache |
| `unstable_cache` leftovers silently uncached | not converted | migrate every call |
| `revalidatePath("/")` no longer refreshes data | data cached by tag | invalidate tags |
| Build timeout in cached fn | promise from runtime API passed as arg | await outside |

## Checklist
- [ ] Inventory of old APIs completed and eliminated
- [ ] Every cached function: explicit `cacheLife`, tags, serializable args
- [ ] Runtime data only outside cache scopes; Suspense boundaries added
- [ ] Mutations: `updateTag`/`revalidateTag(tag,"max")`
- [ ] Production-mode regression pass (logged in/out, after mutations)
