# Route Handlers, proxy.ts and request-level concerns
Read when: building API endpoints/webhooks/streaming responses, migrating `middleware.ts` to `proxy.ts`, doing redirects/rewrites/headers, CORS, rate limiting or optimistic auth redirects.
Targets: Next.js 16.x. `proxy.ts` details verified against nextjs.org/docs/app/getting-started/proxy (lastUpdated 2026-10-29).

## Route Handlers
```ts
// app/api/orders/[id]/route.ts
import { NextRequest } from "next/server";
export async function GET(req: NextRequest, ctx: { params: Promise<{ id: string }> }) {
  const { id } = await ctx.params;
  const user = await getUserFromRequest(req);
  if (!user) return Response.json({ error: { code: "UNAUTHENTICATED" } }, { status: 401 });
  const order = await getOrderFor(user.id, id);               // scope by owner
  if (!order) return Response.json({ error: { code: "NOT_FOUND" } }, { status: 404 });
  return Response.json(order, { headers: { "Cache-Control": "private, no-store" } });
}
export async function POST(req: Request) {
  const parsed = Body.safeParse(await req.json().catch(() => null));
  if (!parsed.success) return Response.json({ error: { code: "VALIDATION_FAILED", details: z.flattenError(parsed.error) } }, { status: 400 });
  return Response.json(await create(parsed.data), { status: 201 });
}
```
- Use Web `Request`/`Response`; named exports per method; `params` is a Promise.
- With Cache Components, handlers are dynamic by default; GET handlers can use cached functions (`"use cache"` in helpers) for shared data. Don't put `"use cache"` directly in the handler body (verify support in your minor).
- Streaming: return `new Response(readableStream)`; SSE with `text/event-stream` and `Cache-Control: no-store`.
- Webhooks: read raw body with `await req.text()` and **verify the signature before parsing**; respond fast (2xx) and queue work (`after()` from `next/server` to run work after the response); make handlers idempotent by event id.
- CORS: handle `OPTIONS` and set explicit `Access-Control-Allow-Origin` (allowlist), never `*` with credentials.
- Runtime: Node.js by default; Edge runtime is not supported with Cache Components (use Node or proxy for edge behaviour).
- Errors: one JSON shape; no stack traces; log with request id.

## proxy.ts (replaces middleware.ts)
```ts
// proxy.ts (project root or src/), single file per project
import { NextResponse, type NextRequest } from "next/server";

export function proxy(request: NextRequest) {
  const { pathname } = request.nextUrl;
  if (pathname.startsWith("/dashboard") && !request.cookies.has("session")) {      // optimistic check only
    const url = new URL("/login", request.url);
    url.searchParams.set("next", pathname);
    return NextResponse.redirect(url);
  }
  const res = NextResponse.next();
  res.headers.set("x-request-id", crypto.randomUUID());
  return res;
}
export const config = { matcher: ["/((?!api|_next/static|_next/image|favicon.ico|.*\\.(?:svg|png|jpg|webp)$).*)"] };
```
Migration: rename `middleware.ts` -> `proxy.ts` and the exported function to `proxy` (default export also OK); there is an official codemod (check `npx @next/codemod@latest` list: verify name) and message page nextjs.org/docs/messages/middleware-to-proxy. The `edge` runtime config is not used by proxy (runs on Node.js: verify for your minor).
Capabilities: redirect, rewrite, modify request/response headers, set cookies, respond directly. Limitations (from the docs): not for slow data fetching or full authorization; `use cache`/`use server` have no effect in proxy and `fetch` caching options don't apply; `revalidateTag` can't be called there.

## What belongs where
| Concern | Place |
|---|---|
| Static redirects/rewrites/headers | `next.config.ts` (`redirects`, `rewrites`, `headers`) |
| Optimistic auth redirect (cookie present?) | proxy |
| A/B bucketing, geo/locale rewrites, nonce for CSP | proxy |
| Real authentication/authorization | data access layer + each action/handler |
| Rate limiting | proxy + shared store (Redis/KV) or edge/CDN/WAF layer |
| Bot checks | CDN/WAF; proxy for light checks |
Keep proxy under a few ms: no DB calls, no heavy libs. Compose by importing helper modules into the single `proxy.ts`.

## CSP with nonce (proxy)
```ts
export function proxy(req: NextRequest) {
  const nonce = Buffer.from(crypto.randomUUID()).toString("base64");
  const csp = `default-src 'self'; script-src 'self' 'nonce-${nonce}' 'strict-dynamic'; style-src 'self' 'nonce-${nonce}'; img-src 'self' blob: data:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'`;
  const headers = new Headers(req.headers);
  headers.set("x-nonce", nonce); headers.set("Content-Security-Policy", csp);
  const res = NextResponse.next({ request: { headers } });
  res.headers.set("Content-Security-Policy", csp);
  return res;
}
```
Nonce-based CSP forces dynamic rendering of pages (no static caching of the HTML) and conflicts with fully static shells: weigh against hash-based/`'self'` policies (verify current guidance in the CSP guide).

## Rate limiting sketch
Use a sliding window in Redis/Upstash keyed by user id or IP (`x-forwarded-for` only from your trusted proxy); return `429` + `Retry-After`; apply to auth routes, actions via helper inside the action (more reliable than proxy for actions).

## Internationalization routing
Locale detection in proxy (rewrite `/` -> `/en`), `[lang]` segment, `generateStaticParams` for locales, `Accept-Language` negotiation with fallback; libraries: next-intl or similar (verify Next 16 support).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Both `middleware.ts` and `proxy.ts` | partial migration | keep only `proxy.ts` |
| Proxy runs on static assets | broad matcher | exclude `_next/static|image`, files |
| Auth bypass via direct action/handler call | auth only in proxy | authorize in each handler/action |
| Webhook signature fails | body parsed before verification | `req.text()` raw first |
| CORS preflight fails | no `OPTIONS` handler | add handler with headers |
| `x-forwarded-*` spoofed | trusting client headers | only behind trusted proxy; set at edge |
| Cached handler returns user data | GET handler cached/shared | `private, no-store`; no shared cache |

## Checklist
- [ ] `proxy.ts` only; thin; matcher excludes assets
- [ ] Handlers: authn/authz, schema validation, uniform errors, explicit cache headers
- [ ] Webhooks: signature verified on raw body, idempotent, fast ack
- [ ] CORS allowlist; rate limits on auth/mutation endpoints
- [ ] CSP strategy chosen consciously (nonce vs static)
