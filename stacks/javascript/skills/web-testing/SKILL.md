---
name: web-testing
description: Use to test web apps: Vitest unit and component tests, Testing Library, MSW, Playwright end-to-end, accessibility and visual checks, flaky tests and CI quality gates.
---

# Web testing

## Quick rules
- Pyramid: many unit/component tests, some integration (real DB/containers), few E2E for critical journeys (sign-in, checkout, core CRUD).
- Component tests: query by role, label, then text (`getByTestId` last); `userEvent`, not `fireEvent`; assert what users see, never state or class names.
- Mock at the network boundary with MSW (`onUnhandledRequest: "error"`); fake timers and fixed system time; no real network or clock in unit tests; don't mock the database driver in integration tests.
- Vitest: share Vite config (`mergeConfig`), explicit imports (`globals: false`), `restoreMocks`/`unstubGlobals`, jsdom for DOM, node for server code, browser mode for layout/real events.
- Playwright: role/label locators, web-first assertions, zero `waitForTimeout`, auth via a setup project and `storageState`, isolated test data per worker, trace on first retry, test the production build.
- Accessibility: `@axe-core/playwright` on key pages and states; at least one keyboard-only journey.
- Visual regression only for stable design-system pages, pinned OS/browser container, masked dynamic regions.
- Every bug fix gets a regression test written red first.
- Flaky test: fix the cause (waits, data isolation, order dependence); quarantine with a ticket; never blanket retries/timeouts.
- CI: `npm ci`, cache, lint + typecheck + unit + build + e2e (sharded), upload reports/traces on failure, required checks on the protected branch.
- Coverage gates apply to changed code; a global vanity percentage is not a quality signal.
- Pin third-party CI actions (verify current versions); least-privilege `permissions`.
- Time and locale deterministic (`TZ=UTC`, fixed locale); seeded random data.

## Where to test what
| Concern | Layer |
|---|---|
| Pure logic, validators | unit |
| Rendering states, a11y roles, form behaviour | component |
| API + DB behaviour | integration (supertest or fetch + container DB) |
| Cross-page flows, auth, payments | Playwright |
| Layout/pixels | visual tests or browser mode |

## References
| File | Read when |
|---|---|
| `references/vitest-unit-component.md` | Vitest config, Testing Library, mocking, timers, coverage, browser mode |
| `references/playwright-e2e.md` | Playwright config, locators, auth state, fixtures, network stubbing, axe, debugging |
| `references/ci-quality-gates.md` | CI pipeline, gates, sharding, flaky policy, test data, reports |
