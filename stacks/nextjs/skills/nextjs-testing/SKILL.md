---
name: nextjs-testing
description: Use for testing Next.js 16 apps: Vitest setup, mocking next/navigation and next/headers, testing Server Actions and Route Handlers, Playwright on the production build, caching and auth E2E, CI.
---

# Next.js testing

## Quick rules
- Unit/integration with Vitest (node env for server code, jsdom for client components); `vite-tsconfig-paths`; alias `server-only` to an empty module; one setup file mocking `next/navigation`, `next/headers`, `next/cache`.
- `redirect()` and `notFound()` throw: mock them to throw and assert with `rejects`.
- Test Server Actions as plain async functions: mock the session helper, use a real disposable test DB, cover validation errors, unauthorized, foreign-tenant resource and success.
- Test Route Handlers by calling `GET/POST(new Request(...))` with `{ params: Promise.resolve(...) }`; webhooks: bad and good signature, idempotency.
- Test `proxy.ts` by calling `proxy(new NextRequest(...))` and asserting redirects/headers.
- Async Server Components are not covered by RTL: extract logic into functions and cover pages in Playwright.
- `"use cache"` is a build transform: unit tests run plain functions; verify caching, revalidation and streaming in E2E against `next start`.
- E2E runs the production build (`next build && next start`) with a readiness URL, seeded disposable DB, auth via a setup project and `storageState`; wait for a hydration-ready marker before interacting.
- Prove revalidation: mutate through the UI, reload, assert fresh content; verify tenant isolation with two user contexts; test unauthenticated redirects, expired sessions, logout.
- Assert SEO basics: title, canonical, OG tags, `sitemap.xml`, `robots.txt`, real 404 status; axe on key pages; one keyboard-only journey.
- CI: lint (ESLint directly), `tsc --noEmit`, unit, build once and share the artifact, shard E2E, upload traces, Lighthouse/bundle budgets.
- Cache `.next/cache` and Playwright browsers; fixed `TZ=UTC`; no real third-party calls (MSW or Playwright routes).
- Preview deployments get a small smoke suite with a protection-bypass token.

## Where to test what
| Concern | Layer |
|---|---|
| Schemas, policy, formatters | Vitest node |
| Client components | Vitest jsdom + RTL |
| Actions, handlers, DAL | Vitest node + test DB |
| Caching, streaming, auth flows | Playwright on `next start` |

## References
| File | Read when |
|---|---|
| `references/unit-integration-testing.md` | Vitest config, Next module mocks, action/handler/proxy tests, client components |
| `references/e2e-caching-ci.md` | Playwright config, hydration waits, caching/revalidation checks, auth state, CI pipeline |
