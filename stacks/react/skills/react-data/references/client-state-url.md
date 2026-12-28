# Client state stores and URL state
Read when: choosing Zustand/Jotai/Redux Toolkit/context, structuring a store, syncing state with the URL, persisting UI state, or fixing over-rendering from global state.
Targets: Zustand 5, Jotai 2, Redux Toolkit 2, nuqs (verify versions with `npm view`). React 19 `useSyncExternalStore` underpins these.

## Decision table
| State kind | Home |
|---|---|
| Server data | query library/loader (not a store) |
| Form input | local state / form lib |
| Filters, sort, page, tab, selected id, search text | URL search params |
| Ephemeral UI (open/closed, hover) | local `useState` |
| Cross-component UI (sidebar, command palette, toasts) | small store or context |
| Auth user/session | server session + context from loader/server; don't mirror tokens in a store |
| Complex client workflows (editor, canvas, wizard) | Zustand/Jotai/Redux Toolkit |
| Persisted prefs | store + `localStorage` persist (non-sensitive only) |
Start local; lift; reach for a store only when props/context become painful.

## Zustand
```ts
import { create } from "zustand";
import { persist, devtools } from "zustand/middleware";

type CartState = { items: Record<string, number>; add: (id: string) => void; clear: () => void };
export const useCart = create<CartState>()(devtools(persist((set) => ({
  items: {},
  add: (id) => set((s) => ({ items: { ...s.items, [id]: (s.items[id] ?? 0) + 1 } })),
  clear: () => set({ items: {} }),
}), { name: "cart", version: 1 })));

const count = useCart((s) => Object.values(s.items).reduce((a, b) => a + b, 0));   // selector: re-render only when result changes
```
Always select slices; returning a new object/array from a selector needs `useShallow` (`import { useShallow } from "zustand/react/shallow"`). One store per domain, actions inside the store. SSR/Next: create the store per request via context (`createStore`) to avoid leaking between users. Persist: bump `version` + `migrate`.

## Jotai (atomic)
```ts
const countAtom = atom(0);
const doubleAtom = atom((get) => get(countAtom) * 2);
const [n, setN] = useAtom(countAtom);
```
Good for fine-grained derived state and many independent values; use `atomWithStorage`, `atomFamily`; scope with `Provider` for SSR/tests.

## Redux Toolkit
Use when the team already uses it, or for strict event-sourced flows/devtools/time travel, large apps with many reducers, RTK Query as the data layer.
```ts
const slice = createSlice({ name: "ui", initialState: { sidebar: true }, reducers: { toggle: (s) => { s.sidebar = !s.sidebar; } } });   // Immer allows "mutation"
export const store = configureStore({ reducer: { ui: slice.reducer } });
export type RootState = ReturnType<typeof store.getState>; export type AppDispatch = typeof store.dispatch;
export const useAppSelector = useSelector.withTypes<RootState>(); export const useAppDispatch = useDispatch.withTypes<AppDispatch>();
```
Never store non-serializable values; use `createSelector` for derived data; listener middleware for side effects.

## Context (no library)
OK for low-churn values (theme, locale, current user, feature flags). Split contexts by update frequency; separate `state` and `dispatch`; for lists of fast-changing data use a store with selectors. With the Compiler, value objects are memoized automatically; without it, `useMemo` the value.

## URL state
```tsx
// framework-agnostic with nuqs (Next/React Router/TanStack: pick adapter) - verify setup for your router
const [q, setQ] = useQueryState("q", parseAsString.withDefault(""));
const [page, setPage] = useQueryState("page", parseAsInteger.withDefault(1));
```
With TanStack Router: `validateSearch` with a schema gives typed search params. React Router: `useSearchParams`. Next: `useSearchParams` + `router.replace` (wrap in `Suspense` for static rendering).
Rules: debounce text input before writing to the URL (or write on submit); `replace` for filter tweaks, `push` for navigation-like changes; keep values small and serializable; validate/parse with defaults (never trust the URL); reset `page` to 1 when filters change; share links must reproduce the view.

## Persistence and sync
`localStorage` for non-sensitive prefs; IndexedDB for larger; version + migrate; ignore parse errors; cross-tab via `storage` event or `BroadcastChannel`; don't persist derived/server data. SSR: avoid reading storage during first render (hydration mismatch): hydrate in an effect or from cookies.

## Performance
Selectors/atoms over whole-store subscriptions; keep state normalized (`Record<id, entity>`); avoid putting rapidly updating values (mouse position, scroll) in React state: use refs, CSS variables or `useSyncExternalStore` with throttling; split heavy lists with virtualization.

## Testing
Reset stores between tests (`useCart.setState(initial, true)`), or create a store per test; render with providers; assert via UI.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Component re-renders on any store change | selecting entire store | selector/`useShallow` |
| "Maximum update depth" with selector | selector returns new object each call | `useShallow` or primitive |
| SSR leaks data across users | module-level store on server | per-request store |
| Hydration mismatch from persisted store | reads `localStorage` at first render | `skipHydration` + rehydrate in effect |
| Back button doesn't restore filters | filters in local state | URL params |
| URL churn on every keystroke | writing each change | debounce / commit on submit |
| Stale persisted shape crashes app | no migration | `version` + `migrate`, schema-validate on load |

## Checklist
- [ ] Server data not duplicated in stores
- [ ] Shareable view state lives in the URL with parsed defaults
- [ ] Selectors everywhere; per-request stores in SSR
- [ ] Persisted state versioned and validated
