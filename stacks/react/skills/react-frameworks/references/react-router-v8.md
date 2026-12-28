# React Router v8 (framework and data modes)
Read when: building or upgrading with React Router (Remix lineage): routes config, loaders/actions, middleware, forms, error handling, SSR/SPA mode, v7 -> v8 migration.
Targets: React Router 8.x (8.0.0 2026-06-17); requires Node 22.22+ and React 19.2.7+; framework mode needs Vite 7+ (verify against reactrouter.com/upgrading/v7). RSC framework mode is still unstable: verify before use.

## v7 -> v8 migration (from the official upgrade page)
1. On v7, enable the `future.v8_*` flags one at a time and ship: `v8_middleware`, `v8_splitRouteModules`, `v8_viteEnvironmentApi`, `v8_passThroughRequests`, `v8_trailingSlashAwareDataRequests`.
2. Upgrade to v8, then **delete the flags** from `react-router.config.ts` (v8 errors if they remain). `splitRouteModules` becomes a top-level option (default `true`; `"enforce"` available).
3. `react-router-dom` is removed: `import { ... } from "react-router"`; DOM-specific `RouterProvider` from `react-router/dom`.
4. `data` removed from `meta` args and `useMatches()`: use `loaderData`.
5. `isSsrBuild`-style custom server config moves to `environments.ssr.build.rollupOptions` (Vite environment API); with Vite 8 the option name may be `rolldownOptions` (verify).
6. `request.url` is no longer normalized (use the new `url` argument); data request URLs change (`/a/b/_.data`): update CDN/cache/rewrite rules.
7. Cloudflare: use `@cloudflare/vite-plugin`'s `cloudflare()` instead of `cloudflareDevProxy`.
Codemods and exact steps live in the upgrade guide: follow it.

## Modes
| Mode | Use | Setup |
|---|---|---|
| Framework | full-stack: file/config routes, SSR or SPA, type-safe route modules, code splitting | `npx create-react-router@latest`; Vite plugin `@react-router/dev/vite` |
| Data | SPA-only with `createBrowserRouter` + loaders/actions | `react-router` |
| Declarative | `<BrowserRouter>` + `<Routes>` only | minimal apps |
Pick Framework mode for new projects needing SSR; Data mode for existing SPAs wanting loaders.

## Routes config
```ts
// app/routes.ts
import { type RouteConfig, index, route, layout, prefix } from "@react-router/dev/routes";
export default [
  index("routes/home.tsx"),
  layout("routes/app-layout.tsx", [
    route("projects", "routes/projects.tsx"),
    route("projects/:id", "routes/project.tsx"),
  ]),
  ...prefix("admin", [route("users", "routes/admin/users.tsx")]),
  route("*", "routes/not-found.tsx"),
] satisfies RouteConfig;
```
`@react-router/fs-routes` for file-system conventions.

## Route module
```tsx
import type { Route } from "./+types/project";           // generated types (react-router typegen)
export async function loader({ params, request, context }: Route.LoaderArgs) {
  const project = await getProject(params.id, { signal: request.signal });
  if (!project) throw data("Not found", { status: 404 });
  return { project };
}
export async function action({ request, params }: Route.ActionArgs) {
  const fd = await request.formData();
  const parsed = ProjectSchema.safeParse(Object.fromEntries(fd));
  if (!parsed.success) return data({ errors: z.flattenError(parsed.error).fieldErrors }, { status: 400 });
  await updateProject(params.id, parsed.data);
  return redirect(`/projects/${params.id}`);
}
export default function Project({ loaderData, actionData }: Route.ComponentProps) { /* … */ }
export function ErrorBoundary({ error }: Route.ErrorBoundaryProps) { /* isRouteErrorResponse(error) … */ }
export function meta({ loaderData }: Route.MetaArgs) { return [{ title: loaderData.project.name }]; }
export const headers = () => ({ "Cache-Control": "private, max-age=0" });
```
Run `npx react-router typegen` (or via dev) for `+types`. `clientLoader`/`clientAction` for browser-only; `HydrateFallback` for SPA-mode loading.

## Forms and mutations
```tsx
import { Form, useNavigation, useFetcher } from "react-router";
<Form method="post"><input name="name" /><button disabled={useNavigation().state === "submitting"}>Save</button></Form>
const fetcher = useFetcher(); <fetcher.Form method="post" action="/like">…</fetcher.Form>   // mutation without navigation
```
After an action, loaders revalidate automatically: no manual invalidation. Optimistic UI via `fetcher.formData`. Use `shouldRevalidate` to skip. Progressive enhancement: forms work without JS in SSR mode.

## Middleware (stable in v8)
```ts
export const middleware: Route.MiddlewareFunction[] = [async ({ request, context }, next) => {
  const user = await getUser(request); if (!user) throw redirect("/login");
  context.set(userContext, user); return next();
}];
```
Context via `createContext()`/`context.get/set` (typed). Use for auth, logging, timing. Always authorize again inside loaders/actions that touch data (middleware may not cover all calls: verify nested-route semantics).

## Rendering and deploy
`react-router.config.ts`: `ssr: true | false`, `prerender: ["/", "/about"]`, `basename`, `appDirectory`. Adapters: `@react-router/node` (`react-router-serve`), Express (`@react-router/express`), Cloudflare, Netlify/Vercel templates, Architect. SPA mode (`ssr: false`) emits static `index.html`; configure a history fallback rewrite.

## Session/auth
`createCookieSessionStorage`/`createSessionStorage` with `httpOnly`, `secure`, `sameSite: "lax"`, `secrets` from env (rotate by prepending); store user id only; commit in `Set-Cookie` header of the redirect response.

## Performance
Parallel nested loaders by default; avoid waterfalls (don't await child data in parent loaders); stream slow data by returning promises (`defer`-style: return unresolved promises and read with `<Await>`/`use`); `prefetch="intent"` on `<Link>`; route code-splitting automatic; cache with `headers` exports and CDN.

## Testing
`createRoutesStub` for component tests with loaders/actions mocked; E2E with Playwright against built server.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `Cannot find module react-router-dom` | removed in v8 | import from `react-router` |
| Build errors about `future.v8_*` | flags left in config | delete after upgrading |
| Types missing for `Route.*` | typegen not run | `react-router typegen` / dev server |
| Stale data after mutation | fetch outside router | use actions/fetchers so loaders revalidate |
| 404 on refresh in SPA mode | no host rewrite | fallback to `index.html` |
| CDN caching breaks navigation | `.data` URLs changed in v8 | update cache rules |
| Secrets leak to client | importing server modules in route component | use `.server.ts` modules |

## Checklist
- [ ] Flags adopted on v7, then removed on v8; imports from `react-router`
- [ ] Loaders/actions validate input and authorize; errors via `data(...)`/`throw redirect`
- [ ] Route `ErrorBoundary` and `meta` per route; types generated
- [ ] CDN/cache rules reviewed for `.data` URLs
