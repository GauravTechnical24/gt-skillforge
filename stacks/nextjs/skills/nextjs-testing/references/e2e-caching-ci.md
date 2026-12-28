# Next.js end-to-end testing, caching verification and CI
Read when: writing Playwright tests for a Next.js app, verifying caching/revalidation/streaming behaviour, testing auth flows, or building the CI pipeline and preview checks.
Targets: Playwright current (verify), Next.js 16.x built with `next build` and served with `next start` (or the standalone server).

## Principles
- E2E runs against a **production build** (`next build && next start`): dev mode doesn't reproduce caching, streaming shells, or prefetch.
- Test critical journeys + things only the full stack can prove: auth, mutations + revalidation, caching, middleware/proxy redirects, metadata, error pages.
- Own the data: seed per test/worker; run against a disposable DB; never against production services.

## Config
```ts
// playwright.config.ts
export default defineConfig({
  testDir: "./e2e", fullyParallel: true, retries: process.env.CI ? 2 : 0,
  use: { baseURL: "http://localhost:3000", trace: "on-first-retry" },
  webServer: { command: "npm run build && npm run start -- -p 3000", url: "http://localhost:3000/api/health", reuseExistingServer: !process.env.CI, timeout: 180_000, env: { DATABASE_URL: process.env.TEST_DATABASE_URL!, NODE_ENV: "production" } },
  projects: [{ name: "setup", testMatch: /.*\.setup\.ts/ }, { name: "chromium", use: { ...devices["Desktop Chrome"], storageState: ".auth/user.json" }, dependencies: ["setup"] }, { name: "webkit", use: { ...devices["Desktop Safari"], storageState: ".auth/user.json" }, dependencies: ["setup"] }],
});
```
Expose `/api/health` for readiness. For standalone output run `node .next/standalone/server.js` (copy `static` and `public`).

## Journeys with hydration safety
SSR pages are visible before hydration. Interact only after the app is interactive: assert a ready marker (e.g. a submit button becomes enabled, or add `data-hydrated` via a tiny client component `useEffect(() => document.body.dataset.hydrated = "1", [])` then `await expect(page.locator("body[data-hydrated]")).toBeAttached()`).
```ts
test("create order and see it listed", async ({ page }) => {
  await page.goto("/orders/new");
  await page.getByLabel("SKU").fill("A1");
  await page.getByRole("button", { name: "Order" }).click();
  await expect(page).toHaveURL(/\/orders\/\w+/);
  await page.goto("/orders");
  await expect(page.getByRole("row", { name: /A1/ })).toBeVisible();        // proves revalidation (updateTag) worked
});
```

## Verifying caching and revalidation
| Check | How |
|---|---|
| Mutation invalidates cached list | create via UI/action, reload list, assert new row (production build) |
| Shared cached data is shared | request twice, assert a side-effect counter endpoint/DB log shows one origin call within `cacheLife` |
| Personalised holes stream per user | two contexts (users A/B): shell identical, dynamic region differs; no leakage |
| Static shell served fast | `page.route` to delay API; assert shell text appears before delayed region |
| Tag webhook works | POST signed payload to `/api/revalidate`, assert content change |
| Time-based expiry | use a short custom `cacheLife` in test config (or fake the clock at origin) rather than waiting minutes |
`NEXT_PRIVATE_DEBUG_CACHE=1` on the test server logs hits/misses for debugging.

## Auth setup
Login once in a setup project and save `storageState`; separate states per role/tenant; also test unauthenticated redirect (`/dashboard` -> `/login?next=…`), expired session, logout (back button doesn't reveal data), cross-tenant URL returns 404.

## Streaming and loading UI
Playwright waits for load by default; to assert skeletons use route delays: `await page.route("**/api/slow", async r => { await new Promise(res => setTimeout(res, 1500)); r.continue(); })` then `expect(skeleton).toBeVisible()` followed by content. For server-side delays add a test-only env flag in the data layer.

## Metadata, SEO and a11y checks
Assert `<title>`, canonical, OG tags via `page.locator('meta[property="og:title"]')`; `GET /sitemap.xml`, `/robots.txt` status and content; 404 pages return 404 (`response.status()`); axe on key pages (`@axe-core/playwright`); keyboard-only journey for the core flow.

## CI pipeline
```yaml
jobs:
  verify:    # lint, tsc, unit
    steps: [checkout, setup-node (node-version-file .nvmrc, cache npm), npm ci, npm run lint, npx tsc --noEmit, npx vitest run]
  build:
    steps: [npm ci, npm run build, upload .next (or standalone) artifact]
  e2e:
    needs: build
    services: { postgres: { image: "postgres:17", env: { POSTGRES_PASSWORD: test }, ports: ["5432:5432"] } }
    steps: [download artifact or rebuild, npx playwright install --with-deps, npm run db:migrate && npm run db:seed:test, npx playwright test --shard=${{ matrix.shard }}/3, upload report/traces if !cancelled()]
```
Cache `.next/cache` between builds (key on lockfile + source hash) to speed Turbopack builds (verify cache dir); pin Postgres image major; run migrations in CI as the same command used in deploys. Preview deployments: run a smoke subset (health, login, one mutation) against the preview URL with a protected bypass token.

## Performance and bundle gates
Lighthouse CI on the production build for key pages (LCP/CLS/TBT budgets); `next build` route table size diff (parse output or use `@next/bundle-analyzer`/Turbopack analyzer: verify tool in 16.x); fail on unexpected client bundle growth.

## Flake control
Unique data per test; avoid shared mutable fixtures; wait on conditions; for cache-time tests inject short lifetimes via env; quarantine with tickets; use `--repeat-each=10` for new tests.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Passes on dev, fails on prod build | tested `next dev` | build + start |
| Click does nothing right after load | pre-hydration interaction | wait for ready marker |
| Cache tests flaky across workers | shared server cache + parallel mutations | isolate data per worker; scope tags per test data |
| CI slow | build each job | build once, upload artifact |
| Auth state invalid mid-run | session TTL short | longer TTL in test env or re-login fixture |
| Preview tests blocked | deployment protection | bypass token header |

## Checklist
- [ ] E2E on production build with seeded disposable DB
- [ ] Hydration-ready waits; role/label locators
- [ ] Revalidation, tenant isolation and auth redirects covered
- [ ] SEO/a11y spot checks; Lighthouse/bundle gates
- [ ] CI builds once, shards E2E, uploads traces
