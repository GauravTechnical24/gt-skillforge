---
name: react-testing
description: Use for testing React apps: Vitest + Testing Library component and hook tests, MSW, feature-slice integration, browser mode, Storybook, Playwright E2E on built apps, a11y and visual tests.
---

# React testing

## Quick rules
- Test behaviour users can observe: query by role, then label, then text (`getByTestId` last); `userEvent` awaited; `findBy*` for async; never assert state, hooks or class names.
- Prefer feature-slice integration tests: real child components, router, query client and providers, network via MSW (`onUnhandledRequest: "error"`).
- Fresh `QueryClient` (`retry: false`, `gcTime: Infinity`), store and router per test; one `renderWithProviders` helper.
- Cover loading, empty, error, success and retry for every async view.
- Fake timers with `userEvent.setup({ advanceTimers })`; fixed system time/locale; stub `matchMedia`, `IntersectionObserver`, `ResizeObserver` in setup.
- Async Server Components: test extracted logic as plain functions, render client leaves, cover the page in Playwright; server actions tested as async functions with mocked session and test DB.
- jsdom for most tests; Vitest browser mode (or Storybook tests) only where layout, focus order, popovers or real events matter.
- Accessibility: role queries plus `toHaveAccessibleName`, axe per key state, focus assertions after dialogs/errors; manual keyboard pass per PR.
- Snapshots: no DOM snapshots; inline snapshots for small data only.
- E2E on the production build with hydration-safe waits (no sleeps), auth via storage state, third parties stubbed, traces on retry.
- Generate or schema-validate MSW handlers so mocks cannot drift from the API.
- Fail tests on unexpected `console.error`.
- Fix flaky tests at the cause; never blanket retries.
- Visual regression only for design-system components in a pinned container.

## Layer table
| Layer | Tool |
|---|---|
| Logic/schemas | Vitest (node) |
| Component + feature | Vitest + RTL + MSW |
| Real-browser behaviour | Vitest browser mode / Storybook tests |
| Journeys | Playwright |

## References
| File | Read when |
|---|---|
| `references/component-testing.md` | setup, queries, interactions, MSW, hooks, timers, server components, a11y assertions |
| `references/integration-e2e-visual.md` | test mix, browser mode, Storybook, Playwright for React, contract drift, CI layout |
