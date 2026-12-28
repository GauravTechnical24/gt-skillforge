# Testing Next.js: unit, component, actions, handlers
Read when: setting up Vitest for a Next.js App Router project, testing Server Actions, Route Handlers, DAL functions, client components, or mocking Next modules.
Targets: Next.js 16.x, Vitest 4.x (+ `@vitejs/plugin-react`), React Testing Library, MSW 2. Official guides exist for Vitest/Jest/Playwright/Cypress: nextjs.org/docs/app/guides/testing (verify).

## What can be unit tested
| Piece | Approach |
|---|---|
| Pure logic, zod schemas, policy, formatters | Vitest (node env) |
| Client Components | Vitest + jsdom + RTL |
| Server Actions / DAL functions | call as async functions with mocked session + real test DB |
| Route Handlers | call exported `GET/POST` with a `Request`; assert `Response` |
| Async Server Components | not supported by RTL in general: extract logic; E2E for the page (some simple ones can be `await`ed and rendered: verify) |
| `proxy.ts` | call `proxy(new NextRequest(url, { headers }))` and assert the returned `NextResponse` headers/redirect |
| Cache behaviour | E2E against `next start`, not unit tests |

## Setup
```bash
npm i -D vitest @vitejs/plugin-react jsdom @testing-library/react @testing-library/user-event @testing-library/jest-dom vite-tsconfig-paths msw
```
```ts
// vitest.config.mts
import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
import tsconfigPaths from "vite-tsconfig-paths";
export default defineConfig({
  plugins: [tsconfigPaths(), react()],
  test: { environment: "jsdom", setupFiles: ["./test/setup.ts"], include: ["**/*.test.{ts,tsx}"], exclude: ["e2e/**", "node_modules/**"], restoreMocks: true },
});
```
Use `// @vitest-environment node` at the top of server-side tests. `server-only` throws outside the Next build: alias it to an empty module in tests:
```ts
// vitest.config.mts -> resolve.alias: { "server-only": new URL("./test/empty.ts", import.meta.url).pathname }
```

## Mocking Next modules
```ts
vi.mock("next/cache", () => ({ revalidatePath: vi.fn(), revalidateTag: vi.fn(), updateTag: vi.fn(), cacheLife: vi.fn(), cacheTag: vi.fn() }));
vi.mock("next/navigation", () => ({
  redirect: vi.fn((url: string) => { throw new Error(`NEXT_REDIRECT:${url}`); }),
  notFound: vi.fn(() => { throw new Error("NEXT_NOT_FOUND"); }),
  useRouter: () => ({ push: vi.fn(), replace: vi.fn(), refresh: vi.fn() }),
  usePathname: () => "/", useSearchParams: () => new URLSearchParams(),
}));
vi.mock("next/headers", () => ({ cookies: async () => ({ get: vi.fn(), set: vi.fn(), delete: vi.fn(), has: vi.fn() }), headers: async () => new Headers() }));
```
Cached functions (`"use cache"`) run as plain functions in Vitest (the directive is a build transform), so unit tests exercise logic, not caching. Alternatively use `next/experimental/testing/server` helpers (e.g. `unstable_doesMiddlewareMatch` for matchers: verify current names).

## Testing a Server Action
```ts
// @vitest-environment node
import { createOrder } from "./actions";
vi.mock("@/server/auth", () => ({ requireUser: vi.fn(async () => ({ id: "u1" })) }));
it("rejects invalid qty", async () => {
  const fd = new FormData(); fd.set("sku", "A1"); fd.set("qty", "0");
  const res = await createOrder({}, fd);
  expect(res.errors?.qty).toBeTruthy();
});
it("creates and redirects", async () => {
  const fd = new FormData(); fd.set("sku", "A1"); fd.set("qty", "2");
  await expect(createOrder({}, fd)).rejects.toThrow(/NEXT_REDIRECT:\/orders\//);
  expect(await db.orders.count({ where: { userId: "u1" } })).toBe(1);
});
it("denies other tenant's resource", async () => { /* arrange foreign resource -> expect forbidden/not found, DB unchanged */ });
```
Use a real test database (container or per-worker schema; transaction rollback per test). Test authorization cases explicitly.

## Testing a Route Handler
```ts
import { POST } from "@/app/api/webhooks/stripe/route";
it("rejects bad signature", async () => {
  const res = await POST(new Request("http://x/api/webhooks/stripe", { method: "POST", body: "{}", headers: { "stripe-signature": "bad" } }));
  expect(res.status).toBe(400);
});
```
Pass `{ params: Promise.resolve({ id: "1" }) }` as second arg for dynamic routes.

## Client components
RTL as usual; wrap in providers; mock `next/navigation` hooks; for `next/image` and `next/link` jsdom rendering works without mocks; `next/font` needs a mock (`vi.mock("next/font/google", () => ({ Inter: () => ({ className: "inter", variable: "--font-inter" }) }))`).
Server Action passed as prop: pass a `vi.fn()` returning state.

## Environment and config
`.env.test` loaded via `@next/env` `loadEnvConfig(process.cwd())` in `test/setup.ts`; never real secrets; disable external calls with MSW (`onUnhandledRequest: "error"`); fixed `TZ=UTC`.

## Type and lint gates
`npx tsc --noEmit` (run after `next typegen`/build so route types exist), ESLint with `eslint-config-next` run directly (not `next lint`: verify), `next build` in CI as the integration gate.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `This module cannot be imported from a Client Component module` in tests | `server-only` import | alias to empty module |
| `redirect()` test hangs/passes wrongly | redirect throws | mock to throw or assert rejects `NEXT_REDIRECT` |
| `cookies()` outside request scope | calling real `next/headers` | mock module |
| Path alias unresolved | no tsconfig paths plugin | `vite-tsconfig-paths` |
| `use cache` not exercised | unit test runs plain function | test caching in E2E on `next start` |
| CSS/image imports fail | no transform | Vitest handles CSS; mock image imports or use `vite-plugin-next-images` alternative (verify) |

## Checklist
- [ ] Node-env tests for actions/handlers/DAL with real test DB; jsdom for components
- [ ] `server-only` aliased; Next modules mocked in one setup file
- [ ] Authorization and validation cases covered per action/handler
- [ ] `tsc`, ESLint, `next build` in CI
