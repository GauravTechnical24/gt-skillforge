# Server Components, Client Components and boundaries
Read when: deciding where `"use client"`/`"use server"` go, passing props across the boundary, composing server and client trees, or fixing serialization/hydration errors.
Targets: React 19.2 with a framework that implements RSC (Next.js App Router, React Router RSC mode (unstable: verify), TanStack Start RSC (verify)). Patch React/RSC packages promptly: RSC had security advisories in 2025-2026.

## Mental model
| | Server Component (default in RSC frameworks) | Client Component (`"use client"`) |
|---|---|---|
| Runs | server only (build or request) | server (SSR) + browser |
| Can | `async/await`, DB/secrets, read files, import heavy libs for free | state, effects, event handlers, browser APIs, context consumers that need state |
| Cannot | `useState`, `useEffect`, event handlers, browser APIs | access server secrets, import server-only modules |
| Bundle | not shipped | shipped |
`"use client"` marks a module as the **entry of the client subtree**: everything it imports becomes client code. Put it at interactive leaves, not at the top of pages/layouts.

## Composition rules
```tsx
// ServerPage.tsx (server)
import { getProduct } from "@/server/products";        // server-only data access
import AddToCart from "./AddToCart";                    // client leaf
import Gallery from "./Gallery";                        // client, receives server-rendered children

export default async function Page({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const product = await getProduct(id);
  return (
    <Gallery images={product.images}>
      <ProductDetails product={product} />              {/* server component passed as children */}
      <AddToCart productId={product.id} />
    </Gallery>
  );
}
```
- A client component can render server components only when they arrive as `children`/props (already rendered): don't `import` a server component into a client file.
- Context providers are client components; wrap `children` in a thin `Providers.tsx` ("use client") placed deep (not around static content that doesn't need it).
- Third-party components using state/effects need a wrapper file with `"use client"` re-exporting them.
- Share non-interactive UI as server components by default; make them client only if imported from client code (shared files then run on both sides).

## Serializable props
Allowed across server -> client: primitives, `Date`, `Map`/`Set`, typed arrays, plain objects/arrays, `Promise` (consumed by `use()`), Server Functions (`"use server"` actions), JSX elements. Not allowed: class instances, functions (other than server actions), symbols, DOM nodes. Strip secrets before passing: pass a DTO, never the full DB row (`password_hash`, tokens end up in the HTML payload).

## Keep server code server-only
```ts
// server/db.ts
import "server-only";            // build error if imported from a client module
export const db = createPool(process.env.DATABASE_URL!);
```
Use `client-only` for browser-only modules. Mark env access in one module. `taint` APIs (`experimental_taintObjectReference`) are experimental (verify).

## Data patterns
| Need | Pattern |
|---|---|
| Read data for a route | `await` in the server component (parallelise with `Promise.all`) |
| Dedupe the same read in a request | wrap in `cache(fn)` from `react` (per-request memo) |
| Stream slow parts | wrap in `<Suspense fallback>`; sibling content shows first |
| Pass a promise to a client component | create on server, pass as prop, `use(promise)` in client under `Suspense` |
| Mutations | Server Functions (`"use server"`) called from `<form action>` or handlers |
```tsx
// avoid waterfalls: start both, await together
const [user, orders] = await Promise.all([getUser(id), getOrders(id)]);
```
Server Functions are public HTTP endpoints: validate input, authenticate and authorize inside each one; return serializable results; never close over secrets in client-bound closures.

## Hydration and rendering
- Client components render on the server first: avoid reading `window`/`localStorage`/`Date.now()`/`Math.random()` during render; use `useEffect`, `useSyncExternalStore` with a server snapshot, or `suppressHydrationWarning` only for known benign text (timestamps).
- Theme/locale from cookies/headers on the server, not from `localStorage` at hydration.
- `useId` for stable ids; React 19 error messages show a diff for mismatches.
- Invalid HTML nesting (`<div>` in `<p>`, `<a>` in `<a>`) causes hydration errors.

## Resource and metadata hints (React 19)
`<title>`, `<meta>`, `<link>` rendered anywhere are hoisted to `<head>`; `<link rel="stylesheet" href precedence="default">` dedupes and orders CSS; `preload`, `preinit`, `prefetchDNS`, `preconnect` from `react-dom` for early hints. Frameworks usually wrap these (e.g. metadata APIs): follow the framework.

## Choosing the boundary
| UI piece | Boundary |
|---|---|
| Static content, layout, data display | server |
| Form with action + pending UI | small client component using `useActionState`/`useFormStatus` (action can be a server function) |
| Modal/dropdown/tabs | client leaf (use native `dialog`/`popover` where possible) |
| Chart/map/editor | client, lazy-loaded (`next/dynamic`/`React.lazy`) |
| Auth-aware navbar | server reads session, passes minimal props to client menu |

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| "You're importing a component that needs useState" | hook in a server file | add `"use client"` to the leaf or split |
| "Functions cannot be passed directly to Client Components" | passing a non-action function | move handler into the client component or use a server action |
| Whole page ships as client JS | `"use client"` on the page/layout | push down to leaves |
| Secrets visible in page source | passed whole object as prop | DTO with allowed fields |
| `Text content does not match` | time/random/locale in render | compute in effect or on server consistently |
| Context missing in server component | context is client-only | read data directly on server; provider in client wrapper |
| Same query runs 5 times | no per-request dedupe | `cache()` wrapper or framework fetch memo |

## Checklist
- [ ] `"use client"` only on interactive leaves; `server-only` on data modules
- [ ] Props crossing the boundary are serializable DTOs without secrets
- [ ] Every server function validates and authorizes
- [ ] Parallel fetches; `Suspense` around slow subtrees
- [ ] No browser APIs during render
