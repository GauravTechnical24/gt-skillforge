# Testing React components and hooks
Read when: writing tests for components, hooks, context-dependent UI, async states, forms, routing and Server/Client components.
Targets: Vitest 4 + `@testing-library/react` 16+ + `@testing-library/user-event` 14 + `@testing-library/jest-dom` + MSW 2 (verify versions). React 19.2.

## Setup
```ts
// vitest.config.ts
export default defineConfig({ plugins: [react()], test: { environment: "jsdom", setupFiles: ["./src/test/setup.ts"], restoreMocks: true } });
// src/test/setup.ts
import "@testing-library/jest-dom/vitest";
import { afterAll, afterEach, beforeAll } from "vitest";
import { cleanup } from "@testing-library/react";
import { server } from "./server";
beforeAll(() => server.listen({ onUnhandledRequest: "error" }));
afterEach(() => { cleanup(); server.resetHandlers(); });
afterAll(() => server.close());
```
Custom `render` that wraps providers (query client with `retry: false`, router, theme, i18n):
```tsx
export function renderWithProviders(ui: React.ReactElement, { route = "/" } = {}) {
  const qc = new QueryClient({ defaultOptions: { queries: { retry: false, gcTime: Infinity }, mutations: { retry: false } } });
  const user = userEvent.setup();
  return { user, qc, ...render(<QueryClientProvider client={qc}><MemoryRouter initialEntries={[route]}>{ui}</MemoryRouter></QueryClientProvider>) };
}
```

## Query priority and assertions
`getByRole(name)` > `getByLabelText` > `getByPlaceholderText` (rare) > `getByText` > `getByDisplayValue` > `getByAltText` > `getByTestId`. Variants: `getBy` (sync, throws), `queryBy` (absence), `findBy` (async). Scope with `within(region)`. Assertions from jest-dom: `toBeVisible`, `toBeDisabled`, `toHaveAccessibleName`, `toHaveAccessibleDescription`, `toHaveValue`, `toBeInvalid`. Use `screen.debug()`/`logRoles` to inspect; Testing Playground for query suggestions.

## Interactions and async
```tsx
it("shows validation error then success", async () => {
  const { user } = renderWithProviders(<Signup />);
  await user.click(screen.getByRole("button", { name: /create account/i }));
  expect(await screen.findByText(/email is required/i)).toBeInTheDocument();
  await user.type(screen.getByLabelText(/email/i), "ada@example.com");
  await user.click(screen.getByRole("button", { name: /create account/i }));
  expect(await screen.findByRole("status")).toHaveTextContent(/welcome/i);
});
```
Always `await user.*`; use `findBy`/`waitFor` for async outcomes; one assertion cluster per behaviour. Don't wrap in manual `act` (RTL does); "not wrapped in act" warnings mean an update after the test ended: await the result.

## Network with MSW
```ts
export const handlers = [http.get("/api/orders/:id", ({ params }) => HttpResponse.json({ id: params.id, status: "paid" }))];
// per-test override
server.use(http.get("/api/orders/:id", () => HttpResponse.json({ message: "boom" }, { status: 500 })));
```
Test loading, success, empty, error, retry. Don't mock `fetch` or the query library.

## Hooks
```tsx
const { result } = renderHook(() => useCounter(2), { wrapper });
act(() => result.current.increment());
expect(result.current.count).toBe(3);
```
Prefer testing hooks through a component when they are tightly UI-bound; `renderHook` for reusable logic.

## Timers, dates, browser APIs
`vi.useFakeTimers({ shouldAdvanceTime: true })` with `userEvent.setup({ advanceTimers: vi.advanceTimersByTime })`; `vi.setSystemTime`; stub `matchMedia`, `IntersectionObserver`, `ResizeObserver`, `scrollTo` in setup; use browser mode for real layout.

## Server Components and actions
Async Server Components can't be rendered by RTL directly: extract logic into plain functions/data access and test those, render the client leaves, or test the page via Playwright. A common approach: `const ui = await Page({ params: Promise.resolve({ id: "1" }) }); render(ui)` works for components with no server-only runtime APIs (verify with your framework). Test server actions as plain async functions with mocked auth/session and a test DB.

## Context, routing, i18n
Provide the real provider with test values rather than mocking `useContext`; router: `MemoryRouter`/`createRoutesStub`/TanStack `createMemoryHistory`; navigation assertions via visible results or location display component; i18n: real instance with a small dictionary, assert on text.

## Accessibility assertions
`expect(await axe(container)).toHaveNoViolations()` (jest-axe / vitest-axe: verify package for Vitest) on key states; assert roles and names; focus: `expect(el).toHaveFocus()` after interactions (dialogs, errors).

## Snapshot policy
No DOM snapshots; use inline snapshots for small serializable outputs (e.g., formatted data). Visual regression via Playwright/Storybook for design-system components.

## What not to test
Implementation details (state values, hook calls, CSS classes), library internals, trivial wrappers, snapshots of whole trees. Test behaviour a user (or caller) can observe.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Test passes but UI broken | mocked too much | MSW + real components |
| `Unable to find role` | wrong name/hidden element | `logRoles`, check `aria-hidden`, use `{ hidden: true }` knowingly |
| Flaky async | not awaiting | `findBy`, `await user` |
| State leaks between tests | shared QueryClient/store | fresh client per test; reset stores |
| `ReferenceError: matchMedia` | jsdom lacks it | stub in setup |
| "Cannot read ... of null" from provider | missing wrapper | `renderWithProviders` |
| Slow suite | `userEvent` delays/real timers | `delay: null` option with fake timers, parallel files |

## Checklist
- [ ] Role/label queries; awaited `userEvent`; no implementation assertions
- [ ] MSW with `onUnhandledRequest: "error"`; fresh providers per test
- [ ] Loading/empty/error/success states covered
- [ ] axe check on main screens; focus asserted after dialogs/errors
