# Vitest mocking, timers, async and test design patterns
Read when: mocking modules/functions/globals/time/network in Vitest, testing async and error paths, writing table tests, snapshots, or fixing mock leakage/hoisting problems.
Targets: Vitest 4.x (`vi` API), MSW 2. Verify signature details in the Vitest docs when behaviour surprises you.

## Mock toolbox
| Tool | Use |
|---|---|
| `vi.fn()` | stand-in function; `.mockReturnValue`, `.mockResolvedValue`, `.mockImplementation`, `.mockRejectedValueOnce` |
| `vi.spyOn(obj, "m")` | wrap an existing method; restore with `mockRestore` (auto with `restoreMocks: true`) |
| `vi.mock("./mod", factory?)` | replace a module (hoisted to top of file) |
| `vi.mocked(fn)` | type helper for mocked imports |
| `vi.hoisted(() => ...)` | create values usable inside hoisted `vi.mock` factories |
| `vi.importActual("./mod")` | partial mocks: spread real module and override parts |
| `vi.stubGlobal("fetch", fn)` / `vi.stubEnv("KEY", "v")` | globals/env; auto-unstub with config flags |
| `vi.useFakeTimers()` / `vi.setSystemTime()` | time control |
| MSW `setupServer()` | HTTP boundary |
```ts
const { sendMail } = vi.hoisted(() => ({ sendMail: vi.fn() }));
vi.mock("./mailer", async (orig) => ({ ...(await orig<typeof import("./mailer")>()), sendMail }));

it("sends welcome mail once", async () => {
  sendMail.mockResolvedValue({ id: "m1" });
  await register({ email: "a@b.co" });
  expect(sendMail).toHaveBeenCalledExactlyOnceWith(expect.objectContaining({ to: "a@b.co" }));
});
```

## What to mock
Mock **boundaries you don't own or can't run in tests**: network (MSW), clock, randomness/ID generators (inject), email/SMS/payment SDKs, filesystem when slow, `Date`. Do not mock the unit's own collaborators deeply, the database driver in integration tests (use a real test DB), or the framework. Prefer dependency injection (pass `clock`, `http`, `repo` as parameters) over module mocking: tests get simpler and types stay honest.

## Time
```ts
beforeEach(() => { vi.useFakeTimers(); vi.setSystemTime(new Date("2026-03-01T10:00:00Z")); });
afterEach(() => vi.useRealTimers());
it("expires session after 30 minutes", async () => {
  const s = createSession();
  await vi.advanceTimersByTimeAsync(30 * 60_000);          // Async variant flushes promises between timers
  expect(s.isExpired()).toBe(true);
});
```
`vi.runAllTimersAsync()` for debounces; with React user events: `userEvent.setup({ advanceTimers: vi.advanceTimersByTime })`. Fake timers also fake `Date` by default; avoid mixing with real network in the same test.

## Async and errors
```ts
await expect(fetchUser("x")).rejects.toThrow(/not found/);
await expect(fetchUser("x")).rejects.toMatchObject({ code: "NOT_FOUND", status: 404 });
expect(() => parse("")).toThrowErrorMatchingInlineSnapshot(`[Error: empty]`);
await expect(Promise.all([a(), b()])).resolves.toEqual([1, 2]);
await vi.waitFor(() => expect(queue.size()).toBe(0), { timeout: 2000, interval: 20 });      // polling assertion
```
Always `await` assertions on promises; use `expect.assertions(n)` when assertions live inside callbacks; test cancellation (`AbortController`), timeouts, retries (count calls), and unhandled rejection paths.

## Table tests and factories
```ts
it.each([
  { input: "  a@b.co ", expected: "a@b.co" },
  { input: "A@B.CO", expected: "a@b.co" },
])("normalizes $input", ({ input, expected }) => { expect(normalizeEmail(input)).toBe(expected); });
```
Build objects with factories (`makeUser({ role: "admin" })`) with sane defaults; deterministic seeds for faker (`faker.seed(1)`); avoid giant JSON fixtures.

## Assertions worth knowing
`toEqual` (deep, ignores undefined props), `toStrictEqual` (types/undefined), `toMatchObject`, `expect.objectContaining/arrayContaining/any`, `toHaveBeenCalledWith`, `toHaveBeenNthCalledWith`, `toHaveBeenCalledExactlyOnceWith`, `expect.soft` (collect failures), `expect.poll(() => ...)` for retrying assertions, custom matchers via `expect.extend`.

## Snapshots
Prefer inline snapshots for small outputs (`toMatchInlineSnapshot`); file snapshots only for stable, reviewed artifacts (generated SQL, rendered emails); never for volatile data (dates, ids: use property matchers); update intentionally (`vitest -u`), review diffs in PRs.

## Testing modules with side effects
`vi.resetModules()` + dynamic `await import("./mod")` to re-evaluate module state (env-dependent config); `vi.doMock` (non-hoisted) when the mock depends on runtime values.

## DOM/browser APIs in jsdom
Stub `matchMedia`, `ResizeObserver`, `IntersectionObserver`, `scrollTo`, `crypto.randomUUID` (if missing) in setup; use `vi.stubGlobal`; for layout-dependent behaviour use browser mode.

## Concurrency and isolation
Tests within a file run sequentially unless `describe.concurrent`; don't share mutable fixtures across tests; reset mocks (`mockReset` clears implementations; `clearMocks` only call history; `restoreMocks` restores spies); use `afterEach` cleanup for timers, servers, DB rows.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| "There are no vi.mock calls" / factory references outer variable error | hoisting | `vi.hoisted` for shared values |
| Mock persists into other tests | not reset | `restoreMocks`/`clearMocks` config, `afterEach` |
| Real network call in a test | missing MSW handler | `onUnhandledRequest: "error"` |
| Fake timers hang `await` | promise depends on real timers | use `advanceTimersByTimeAsync`/`runAllTimersAsync` |
| `toEqual` passes but object has extra undefined | semantics | `toStrictEqual` |
| ESM module namespace can't be spied | non-configurable export | mock the module or inject dependency |
| Flaky timing assertions | real sleeps | fake timers/`vi.waitFor` |

## Checklist
- [ ] Mock only boundaries; DI preferred; shared mocks via `vi.hoisted`
- [ ] Mocks/timers/env auto-restored by config
- [ ] Async assertions awaited; error and cancellation paths covered
- [ ] Table tests + factories; minimal, reviewed snapshots
