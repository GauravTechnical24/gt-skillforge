# TanStack Start 1.0 and TanStack Router
Read when: building with TanStack Start/Router: file routes, typed search params, loaders, server functions, middleware, auth, SSR/deploy.
Targets: TanStack Start 1.0 (stable 2026-10-13; needs Vite 8) with `@tanstack/react-router` and `@tanstack/react-start` (pin versions together; check `npm view`). A reflected-XSS CVE was fixed in Sept 2026: stay on the latest patch. API names below follow the current docs; older posts use different names (e.g. `inputValidator` vs `validator`): verify against your installed version.

## When to choose
| Need | Pick |
|---|---|
| End-to-end type-safe routing + server functions, Vite-based, not RSC-first | TanStack Start |
| SPA only with typed routes/search params | TanStack Router + Vite |
| RSC, largest ecosystem | Next.js |
| Loader/action model, web-standard forms | React Router |

## Project shape
```
src/
  routes/__root.tsx          # root layout, <HeadContent/>, <Scripts/>
  routes/index.tsx
  routes/posts/$postId.tsx   # dynamic segment
  routes/_authed.tsx         # pathless layout route (auth guard)
  routes/_authed/dashboard.tsx
  router.tsx                 # createRouter({ routeTree, context })
  routeTree.gen.ts           # generated: commit or gitignore consistently
  server/*.server.ts         # server-only helpers
  features/*.functions.ts    # createServerFn wrappers (importable anywhere)
vite.config.ts               # tanstackStart() plugin + viteReact()
```

## Route with loader, search params, query
```tsx
import { createFileRoute } from "@tanstack/react-router";
import { z } from "zod";

export const Route = createFileRoute("/posts/")({
  validateSearch: z.object({ page: z.coerce.number().int().min(1).catch(1), q: z.string().optional() }),
  loaderDeps: ({ search }) => ({ page: search.page, q: search.q }),    // loader re-runs when these change
  loader: ({ deps, context }) => context.queryClient.ensureQueryData(postsQuery(deps)),
  component: Posts,
  errorComponent: ({ error }) => <p role="alert">{error.message}</p>,
  pendingComponent: Skeleton,
});
function Posts() {
  const search = Route.useSearch(); const navigate = Route.useNavigate();
  const { data } = useSuspenseQuery(postsQuery(search));
  return <button onClick={() => navigate({ search: (s) => ({ ...s, page: s.page + 1 }) })}>Next</button>;
}
```
Search params are typed, validated JSON in the URL; links are type-checked (`<Link to="/posts/$postId" params={{ postId }}>`). Integrate TanStack Query by passing `queryClient` via router context and setting `defaultPreloadStaleTime: 0`.

## Server functions
```ts
// features/posts.functions.ts
import { createServerFn } from "@tanstack/react-start";
import { z } from "zod";
export const createPost = createServerFn({ method: "POST" })
  .validator(z.object({ title: z.string().min(1).max(120) }))      // older: .inputValidator (verify)
  .middleware([authMiddleware])
  .handler(async ({ data, context }) => {
    return db.posts.insert({ ...data, authorId: context.user.id });
  });
```
- GET is default; use POST for writes. Inputs arrive as `data`.
- Throw `redirect({ to: "/login" })` or `notFound()` from handlers/loaders; thrown `Error`s serialize to the client.
- Server-only code lives in `*.server.ts` and is imported statically inside handlers; the build replaces handlers with RPC stubs in client bundles; avoid dynamic `import()` of server modules (verify).
- Every server function is a public endpoint: validate input, authenticate, authorize per resource. `beforeLoad` guards are UX, not a data boundary.

## Middleware and auth
```ts
export const authMiddleware = createMiddleware().server(async ({ next }) => {
  const session = await getSession();            // read cookie via helper (e.g. getRequest/getCookie utilities: verify names)
  if (!session) throw redirect({ to: "/login" });
  return next({ context: { user: session.user } });
});
```
Cookie sessions (httpOnly/secure/sameSite) via a maintained library (Better Auth, Auth.js adapters, Clerk, Lucia-style custom: choose one). Route guard: `beforeLoad` in `_authed.tsx` throws `redirect`; still protect data in server functions.

## SSR, streaming, rendering modes
SSR + streaming by default; per-route `ssr: false` or `"data-only"` (verify option names); prerender/static: Start's `prerender` option in the plugin config (verify). Head management: `head()` route option returns `meta/links/scripts`; set title/description/OG per route.

## Deploy
Nitro-based targets: Node server, Cloudflare Workers, Netlify, Vercel, Bun (configure via the plugin's `target`/Nitro preset: verify option names). Env vars: only `VITE_*` are client-exposed; server secrets read in server functions. Add health route and logging middleware.

## Testing
Unit-test pure server-function logic by extracting services; component tests with router test helper (`createMemoryHistory` + `createRouter`); Playwright for flows against `vite build && node .output/server/index.mjs` (path: verify).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Server secret in client bundle | server module imported in route component | `*.server.ts` + only inside handlers |
| Types stale after adding route | route tree not regenerated | run dev/build or `tsr generate` |
| Loader doesn't refetch on search change | missing `loaderDeps` | declare deps |
| Router/Start version mismatch errors | unpinned packages | pin together |
| Unauthorized data access | guard only in `beforeLoad` | middleware/authz in each function |
| Hydration mismatch | non-deterministic render | consistent server/client rendering |

## Checklist
- [ ] Start/Router/Query versions pinned together; latest security patch
- [ ] Search params validated with a schema; `loaderDeps` set
- [ ] Server functions: validator + auth middleware + resource authorization
- [ ] Server-only code isolated in `.server` modules
- [ ] Deploy target preset configured and smoke-tested
