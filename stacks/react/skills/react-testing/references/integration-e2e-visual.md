# React integration, E2E, visual and contract testing
Read when: testing multi-component flows, setting up Storybook interaction/visual tests, Playwright against a React app, component testing in a real browser, or deciding the test mix.
Targets: Vitest browser mode (4.x), Playwright, Storybook 9/10 (verify), React 19.2.

## Test mix for a React app
| Layer | Share | Tool |
|---|---|---|
| Unit (utils, reducers, schemas) | 20-30% | Vitest (node) |
| Component/integration (feature slice with providers + MSW) | 50-60% | Vitest + RTL |
| Browser component tests (layout, real events, a11y tree) | selective | Vitest browser mode or Playwright CT (verify status) / Storybook test runner |
| E2E (critical journeys on a built app) | 5-10% | Playwright |
| Visual regression | design-system only | Storybook + Chromatic/Playwright screenshots |
Prefer **feature-slice integration tests**: render the route/feature with real child components, router, query client and MSW; assert user-visible outcomes. They give most confidence per second.

## Vitest browser mode (real DOM)
```ts
// vitest.config.ts
import { playwright } from "@vitest/browser-playwright";      // provider package name: verify for your Vitest version
export default defineConfig({ test: { projects: [
  { extends: true, test: { name: "unit", environment: "jsdom", include: ["src/**/*.test.tsx"] } },
  { extends: true, test: { name: "browser", include: ["src/**/*.browser.test.tsx"],
      browser: { enabled: true, provider: playwright(), instances: [{ browser: "chromium" }] } } },
] } });
```
```tsx
import { render } from "vitest-browser-react";
import { page } from "@vitest/browser/context";
test("menu opens with keyboard", async () => {
  render(<NavMenu />);
  await page.getByRole("button", { name: "Menu" }).click();
  await expect.element(page.getByRole("menu")).toBeVisible();
});
```
Use for popovers/dialogs/focus order, CSS-dependent visibility, drag/resize, canvas. Slower than jsdom: reserve for what jsdom can't do.

## Storybook as test harness
Stories per state (default, loading, error, empty, disabled, long text, RTL, dark). `play` functions drive interactions with Testing Library APIs; `@storybook/addon-a11y` runs axe per story; the Vitest addon runs stories as tests (verify setup for your Storybook major); visual diffs via Chromatic or Playwright screenshots in a pinned container. Mock data with MSW addon.

## Playwright against a React app
- Test the built app (`vite build && vite preview`, or framework `build && start`).
- Locators by role/label; `data-testid` only where roles are ambiguous.
- Auth via setup project + `storageState`; per-worker test data.
- Stub flaky third parties (maps, analytics, payment iframes) with `page.route`; use provider test modes for payment.
- Capture traces on retry; run Chromium + WebKit (+ Firefox) in CI sharded.
- Wait for hydration before interacting in SSR apps: assert on an interactive-ready signal (e.g. enabled button, `data-hydrated` attribute set in a root effect) rather than sleeping.
```ts
await page.goto("/checkout");
await expect(page.getByRole("heading", { name: "Checkout" })).toBeVisible();
await page.getByLabel("Card number").fill("4242 4242 4242 4242");   // provider test card
await page.getByRole("button", { name: "Pay" }).click();
await expect(page).toHaveURL(/\/orders\/\w+/);
```

## Contract and API drift
Generate MSW handlers/types from OpenAPI (`msw-auto-mock`, `openapi-msw`) or validate responses with the shared zod schema in MSW handlers so mocks can't drift. Optional Pact consumer tests for multi-team APIs. Run a nightly E2E against staging for real-integration drift.

## Performance tests
React Profiler `onRender` assertions are brittle; rather: Lighthouse CI budgets, Playwright `performance.measure` on interactions, bundle-size limits (`size-limit`), and INP monitoring in production with `web-vitals`.

## Reliability rules
Deterministic data/time/locale; no real network in component tests; unique data per test; avoid test order coupling; fail on console errors/warnings in tests (spy `console.error` and assert none, allowlisting known noise); run `--repeat-each` on new E2E tests before merging.

## CI
Parallel jobs: lint+types, unit/integration, browser tests, E2E shards, Storybook build + visual. Cache `node_modules` and Playwright browsers. Publish reports (HTML, traces) as artifacts. Gate merges on required checks.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| E2E clicks before hydration, nothing happens | SSR app not interactive yet | wait for ready signal |
| Visual diffs everywhere | OS/font differences | pinned container, same image local/CI |
| Browser-mode tests flaky | animations/timeouts | disable motion, use expect.element retries |
| Mocks drift from API | hand-written handlers | schema-validated/generated handlers |
| Stories not tested | only visual review | play functions + a11y addon in CI |
| Slow CI | everything in E2E | move checks down the pyramid |

## Checklist
- [ ] Feature-slice integration tests with real providers + MSW
- [ ] Browser tests only for what jsdom can't verify
- [ ] E2E on the production build with hydration-safe waits
- [ ] Stories per state with a11y checks; visual tests pinned
- [ ] Console errors fail tests
