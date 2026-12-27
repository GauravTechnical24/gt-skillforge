# Vitest unit and component testing
Read when: configuring Vitest, writing unit/component tests, mocking modules/network/time, measuring coverage, or choosing browser mode vs jsdom.
Targets: Vitest 4.x with Vite 8 (verify with `npm view vitest version`; match Vitest to your Vite major). Testing Library, MSW 2.

## Install and config
```bash
npm i -D vitest @vitest/coverage-v8 jsdom @testing-library/react @testing-library/user-event @testing-library/jest-dom msw
```
```ts
// vitest.config.ts
import { defineConfig, mergeConfig } from "vitest/config";
import viteConfig from "./vite.config";
export default mergeConfig(viteConfig, defineConfig({
  test: {
    environment: "jsdom",                 // "node" for server code (use per-file `// @vitest-environment node`)
    setupFiles: ["./test/setup.ts"],
    globals: false,                       // import { describe, it, expect } explicitly
    include: ["src/**/*.test.{ts,tsx}"],
    restoreMocks: true, clearMocks: true, unstubGlobals: true,
    coverage: { provider: "v8", reporter: ["text", "lcov"], include: ["src/**"], exclude: ["**/*.d.ts", "**/*.stories.*"],
                thresholds: { lines: 80, branches: 70 } },
  },
}));
```
```ts
// test/setup.ts
import "@testing-library/jest-dom/vitest";
import { afterEach } from "vitest";
import { cleanup } from "@testing-library/react";
afterEach(cleanup);
```
Run: `vitest` (watch), `vitest run` (CI), `vitest run --coverage`, `vitest related src/a.ts`, `vitest --project unit`. Use `test.projects` (workspace) to split `unit` (node/jsdom) and `browser` projects.

## Unit test shape
```ts
import { describe, it, expect, vi } from "vitest";
describe("priceWithTax", () => {
  it.each([[1000, 0.2, 1200], [0, 0.2, 0]])("%i at %f -> %i", (net, rate, gross) => {
    expect(priceWithTax(net, rate)).toBe(gross);
  });
  it("rejects negative amounts", () => { expect(() => priceWithTax(-1, 0.2)).toThrow(/negative/); });
});
```
Arrange-Act-Assert; one behaviour per test; names state behaviour; table tests via `it.each`; no logic (loops/ifs) in tests; deterministic data via factories (`@faker-js/faker` with a fixed seed).

## Component tests (Testing Library)
```tsx
it("submits the form", async () => {
  const user = userEvent.setup();
  const onSave = vi.fn();
  render(<ProfileForm onSave={onSave} />);
  await user.type(screen.getByLabelText(/name/i), "Ada");
  await user.click(screen.getByRole("button", { name: /save/i }));
  expect(onSave).toHaveBeenCalledWith({ name: "Ada" });
  expect(await screen.findByRole("status")).toHaveTextContent(/saved/i);
});
```
Query priority: `getByRole` > `getByLabelText` > `getByText` > `getByTestId` (last resort). Use `findBy*` for async, `queryBy*` to assert absence. Assert user-visible results, not internal state/class names. `userEvent` (not `fireEvent`).

## Mocking
| Target | Technique |
|---|---|
| HTTP | MSW (`setupServer(...handlers)`; `server.listen({ onUnhandledRequest: "error" })`, `resetHandlers` after each) |
| Module | `vi.mock("./api")` (hoisted); `vi.mocked(fn)`; prefer injecting dependencies |
| Spy | `vi.spyOn(obj, "method")` |
| Timers | `vi.useFakeTimers()`; `await vi.advanceTimersByTimeAsync(1000)`; `vi.useRealTimers()` in cleanup |
| Date | `vi.setSystemTime(new Date("2026-01-01T00:00:00Z"))` |
| Env | `vi.stubEnv("API_URL", "http://x")` |
| Globals | `vi.stubGlobal("matchMedia", ...)`, `IntersectionObserver` stubs in setup |
| Random | inject seeded RNG |
Don't mock what you own deeply (the unit under test) or the DB driver for integration tests. Reset in `afterEach`.

## Snapshots
Inline snapshots only for small, stable, intentional output (`toMatchInlineSnapshot`); never snapshot whole DOM trees; review diffs.

## Browser mode (real browser)
`test.browser: { enabled: true, provider: playwright(), instances: [{ browser: "chromium" }] }` (provider API: verify for your Vitest version) with `vitest-browser-react`/`@vitest/browser` locators. Use for layout/CSS/real events/Web APIs that jsdom lacks; keep jsdom/node for fast pure tests.

## Type testing
`expectTypeOf(fn).parameter(0).toEqualTypeOf<string>()` in `*.test-d.ts` run with `vitest typecheck`.

## Performance and flakiness
Run files in parallel (default); avoid shared global state; `--pool=threads|forks` if native modules misbehave; slow test -> check unmocked network/timers; retry only with a tracking issue (`retry: 0` default).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `document is not defined` | node environment | `environment: "jsdom"` or per-file comment |
| Mock not applied | import order/`vi.mock` path mismatch | mock same specifier; hoisting rules |
| "not wrapped in act" warnings | state update after test end | `await findBy*`, `await user.*` |
| Tests leak across files | global stubs | `unstubGlobals`, `restoreMocks` |
| Path alias fails | config not shared | `mergeConfig(viteConfig, ...)` |
| Coverage includes generated code | no include/exclude | set `coverage.include/exclude` |

## Checklist
- [ ] jsdom/node/browser chosen per file purpose; setup file present
- [ ] Network via MSW with `onUnhandledRequest: "error"`
- [ ] Role/label queries, `userEvent`, no implementation assertions
- [ ] Fake timers restored; mocks reset automatically
- [ ] Coverage thresholds on changed code, not a vanity global number
