---
name: web-testing
description: Use to test web apps: Vitest/Jest unit tests, Testing Library component tests, Playwright end-to-end, accessibility and visual checks, CI setup.
---

# Web testing

- **Unit/component:** Vitest (Vite projects) or the project's runner; Testing Library: query by role/label/text, interact with `userEvent`, assert what users see; no implementation-detail assertions (state, class names).
- **Mocking:** mock the network boundary (MSW) rather than internal modules; fake timers for time; no real network or clock.
- **E2E:** Playwright for critical journeys (sign-in, checkout, core CRUD): role/label locators, auto-wait (no fixed sleeps), isolated test data, trace on first retry, run Chromium + WebKit + Firefox in CI as appropriate.
- **Accessibility:** `@axe-core/playwright` or jest-axe on key pages; keyboard-only path in at least one E2E.
- **Visual:** screenshot tests only for stable design-system components.
- **Server code:** supertest-style HTTP tests or direct handler tests with a real test DB (containers/transactions rolled back), not mocks of the DB layer.
- CI: install with the lockfile (`npm ci`), cache, run lint + typecheck + unit + build + e2e; upload Playwright traces on failure.
- A bug fix gets a regression test. Flaky test → fix the cause (waits, data isolation), never blanket retries.
