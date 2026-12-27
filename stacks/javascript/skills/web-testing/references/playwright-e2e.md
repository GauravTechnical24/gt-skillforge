# Playwright end-to-end testing
Read when: setting up Playwright, writing stable E2E/accessibility/visual tests, handling auth state, fixtures, network control, or debugging flaky tests.
Targets: `@playwright/test` current (verify with `npm view @playwright/test version`). Browsers: Chromium, Firefox, WebKit.

## Setup
```bash
npm init playwright@latest        # or: npm i -D @playwright/test && npx playwright install --with-deps
```
```ts
// playwright.config.ts
import { defineConfig, devices } from "@playwright/test";
export default defineConfig({
  testDir: "./e2e",
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 4 : undefined,
  reporter: [["html", { open: "never" }], ["list"]],
  use: { baseURL: "http://localhost:3000", trace: "on-first-retry", screenshot: "only-on-failure", video: "retain-on-failure" },
  webServer: { command: "npm run build && npm run start", url: "http://localhost:3000", reuseExistingServer: !process.env.CI, timeout: 120_000 },
  projects: [
    { name: "setup", testMatch: /auth\.setup\.ts/ },
    { name: "chromium", use: { ...devices["Desktop Chrome"], storageState: ".auth/user.json" }, dependencies: ["setup"] },
    { name: "webkit", use: { ...devices["Desktop Safari"], storageState: ".auth/user.json" }, dependencies: ["setup"] },
    { name: "mobile", use: { ...devices["Pixel 7"], storageState: ".auth/user.json" }, dependencies: ["setup"] },
  ],
});
```
Test the production build (`build + start`) in CI, not the dev server.

## Locators and assertions
| Prefer | Example |
|---|---|
| Role | `page.getByRole("button", { name: "Pay now" })` |
| Label | `page.getByLabel("Email")` |
| Text | `page.getByText("Order confirmed")` |
| Test id (fallback) | `page.getByTestId("cart-count")` |
| Avoid | CSS/XPath chains, `nth()` without reason |
Use web-first assertions that auto-retry: `await expect(locator).toBeVisible()`, `toHaveText`, `toHaveURL`, `toHaveCount`. Never `page.waitForTimeout()`; wait for a condition (`expect.poll`, `waitForResponse`, `locator.waitFor`). Scope with `locator.filter({ hasText })` and `within` chaining.

## Auth once, reuse
```ts
// e2e/auth.setup.ts
import { test as setup, expect } from "@playwright/test";
setup("sign in", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Email").fill(process.env.E2E_USER!);
  await page.getByLabel("Password").fill(process.env.E2E_PASS!);
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL("/dashboard");
  await page.context().storageState({ path: ".auth/user.json" });
});
```
Add `.auth/` to `.gitignore`. Use dedicated test accounts from CI secrets; for multi-role use one storage state per role.

## Fixtures and page objects
```ts
import { test as base } from "@playwright/test";
class CartPage { constructor(private page: Page) {} async add(name: string) { await this.page.getByRole("article", { name }).getByRole("button", { name: "Add" }).click(); } }
export const test = base.extend<{ cart: CartPage }>({ cart: async ({ page }, use) => { await use(new CartPage(page)); } });
```
Keep page objects thin (actions + locators, no assertions hiding intent). Create test data via API/DB seeding per test or worker (`testInfo.workerIndex` for unique names), clean up after; tests must be independent and parallel-safe.

## Network control
```ts
await page.route("**/api/recommendations", (r) => r.fulfill({ json: [] }));          // stub third-party/slow
await page.route("**/api/pay", (r) => r.fulfill({ status: 500 }));                    // error path
const resp = page.waitForResponse((r) => r.url().includes("/api/orders") && r.ok());
await page.getByRole("button", { name: "Place order" }).click(); await resp;
```
Block analytics/ads in tests; assert on requests when contract matters. Don't mock your own backend in "E2E": use it or call it integration/component tests.

## Accessibility and visual
```ts
import AxeBuilder from "@axe-core/playwright";
expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
await expect(page).toHaveScreenshot("home.png", { maxDiffPixelRatio: 0.01, mask: [page.locator(".clock")] });
```
Visual snapshots: pin OS/browser (run in the same Docker image locally and in CI), disable animations (`animations: "disabled"` default), mask dynamic regions; limit to stable design-system pages. Include one keyboard-only journey (`page.keyboard.press("Tab")`, `toBeFocused()`).

## Debugging
`npx playwright test --ui`, `--debug`, `--headed`, `npx playwright show-trace trace.zip`, `npx playwright codegen url` (then rewrite locators), `page.pause()`. Upload `playwright-report/` and traces as CI artifacts.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Flaky click | element animating/covered | assertions auto-wait; fix overlay; `trial` click to inspect |
| Passes locally, fails CI | different data/timezone/viewport | set `timezoneId`, `locale`, seed data |
| Tests interfere | shared account/records | per-worker data |
| Slow suite | login in every test | storage state; API shortcuts |
| Snapshot diffs on font rendering | OS differences | run in pinned container |
| Strict mode violation | locator matches many | refine with role/name/filter |

## Checklist
- [ ] Role/label locators; zero fixed sleeps
- [ ] Auth via setup project; isolated data
- [ ] Trace on retry; artifacts uploaded in CI
- [ ] Critical journeys + one a11y pass + one keyboard journey
- [ ] Production build under test
