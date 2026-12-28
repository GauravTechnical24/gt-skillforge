# Revalidation patterns: tags, webhooks, CMS, per-user data, ISR-like flows
Read when: designing tag schemes, invalidating after writes/webhooks/CMS publishes, mixing time-based and on-demand revalidation, caching per-user or personalised content, or building a read-your-writes UX.
Targets: Next.js 16.x. `revalidateTag(tag, profile)` signature verified at nextjs.org/docs/app/api-reference/functions/revalidateTag (lastUpdated 2026-11-16).

## Function matrix
| Function | Where callable | Semantics |
|---|---|---|
| `updateTag(tag)` | Server Actions only | expire now; next request waits for fresh data; refreshes client router cache (read-your-own-writes) |
| `revalidateTag(tag, "max")` | Server Actions, Route Handlers | mark stale; serve stale while revalidating in the background (recommended default) |
| `revalidateTag(tag, { expire: 0 })` | same | stale never served; blocking revalidation (use from webhooks when immediate freshness needed) |
| `revalidateTag(tag)` (one arg) | deprecated | behaves like `{ expire: 0 }`; migrate |
| `revalidatePath(path, "page"\|"layout")` | actions, handlers | invalidate route output |
| `refresh()` | actions (verify) | refresh uncached data for the current route |
Not callable from `proxy.ts` or Client Components. Tags are case-sensitive, <= 256 chars. Revalidation is triggered by the next request, not eagerly.

## Tag design
| Pattern | Example | Use |
|---|---|---|
| Collection | `products` | list pages/menus |
| Entity | `product:123` | detail pages |
| Scoped | `orders:user:42` | per-owner lists |
| Relationship | `category:7` | pages that embed a category |
Tag at read time with every tag that could invalidate it; invalidate narrowly on write. Avoid one global tag. Keep a small helper module: `tags.ts` exporting `tags.product(id)`.

## Pattern 1: dashboard edit (read-your-writes)
```ts
"use server";
export async function renameProject(id: string, name: string) {
  const user = await requireUser(); await assertCanEdit(user.id, id);
  await db.projects.update(id, { name });
  updateTag(`project:${id}`); updateTag(`projects:user:${user.id}`);
}
```
User sees fresh data immediately after the action returns.

## Pattern 2: CMS/webhook publish
```ts
// app/api/revalidate/route.ts
export async function POST(req: Request) {
  const raw = await req.text();
  if (!verifySignature(raw, req.headers.get("x-signature"), process.env.CMS_WEBHOOK_SECRET!)) return new Response("unauthorized", { status: 401 });
  const { type, id } = JSON.parse(raw);
  revalidateTag(`${type}:${id}`, "max");           // or { expire: 0 } for immediate removal
  revalidateTag(`${type}s`, "max");
  return Response.json({ ok: true });
}
```
Verify signature on the raw body; allowlist event types; idempotent; no secrets in query strings.

## Pattern 3: time-based + on-demand
`cacheLife("hours")` + `cacheTag("news")`: content refreshes hourly automatically and immediately when editors publish. For feeds with unpredictable updates choose short `revalidate` rather than relying only on webhooks.

## Pattern 4: personalised pages
Static shell + dynamic holes: product info cached, price/recs per user under `Suspense`. If per-user data is expensive and reusable, cache with the user id as an argument: `getRecs(userId)` + tag `recs:${userId}`; memory grows with users: prefer `use cache: remote`/external cache (Redis) for large cardinality, and keep TTL short. Never cache with a key that omits an authorization-relevant input.

## Pattern 5: paginated/filtered lists
Pass `page`/filters as arguments to the cached function (each combo = entry). Tag with the collection; cap cardinality (validate allowed filters). For infinite feeds use short `cacheLife` or dynamic + Suspense.

## Pattern 6: static generation with fallback
`generateStaticParams` returns popular ids; others render on demand and are cached afterwards via their cached data functions; `notFound()` for missing ids; `dynamicParams` semantics under Cache Components: verify in docs for your minor.

## External caches and CDNs
Next sets `Cache-Control`/`x-nextjs-*` headers; for CDNs in front: purge by surrogate key or rely on `stale-while-revalidate`; verify that HTML for dynamic holes isn't cached by the CDN (`private`/`no-store` where personal); use `s-maxage` only for fully static outputs. Self-hosting multiple instances: configure `cacheHandlers` (shared Redis) so tag invalidation is global (see Distributed Tag Coordination in docs).

## Observability of cache
`NEXT_PRIVATE_DEBUG_CACHE=1` locally; log `x-nextjs-cache`-style headers where present (verify); metrics: hit ratio per tag via instrumentation wrapper around cached functions (count calls vs executions); alert on origin load spikes after deploys (in-memory entries are lost per deploy).

## Testing revalidation
Integration test: call the action/handler, then fetch the page with `next start` and assert content changed; unit-test tag helpers; contract-test webhook signature verification; don't rely on `next dev` to prove caching.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `updateTag` throws "only in Server Actions" | called in Route Handler | `revalidateTag(tag, { expire: 0 })` |
| TypeScript error on `revalidateTag(tag)` | two-arg signature | add `"max"` |
| Stale list after create | list tag not invalidated | invalidate collection and entity tags |
| Revalidate endpoint abused | no auth | signature/secret, rate limit |
| Memory growth | per-user entries in-memory | remote cache or shorter life/limit cardinality |
| Webhook retried, double work | not idempotent | dedupe by event id |
| Changes appear after one extra refresh | `revalidateTag(tag,"max")` is SWR | use `updateTag` in actions |

## Checklist
- [ ] Tag taxonomy documented; every cached read tagged
- [ ] Actions use `updateTag`; webhooks use `revalidateTag` with explicit profile
- [ ] Webhook signatures verified on raw body; idempotent
- [ ] Per-user caching has user in the key and bounded cardinality
- [ ] Multi-instance cache coordination decided
