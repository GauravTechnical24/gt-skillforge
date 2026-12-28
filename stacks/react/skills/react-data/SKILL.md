---
name: react-data
description: Use for React data and state: TanStack Query v5, client stores (Zustand/Jotai/Redux Toolkit), URL state, use() and Suspense, error boundaries, caching and optimistic updates.
---

# React data and state

## Quick rules
- Server state is not client state: use TanStack Query (or framework loaders); never copy query data into `useState`.
- Query keys are arrays containing every input of the query function, built by key factories; share `queryOptions()` objects between hooks, prefetch and loaders; pass `signal` to `fetch`.
- Set `staleTime` deliberately per resource (default 0 refetches constantly); `retry` only for network/5xx/429, never 4xx.
- Mutations invalidate by key prefix or `setQueryData`; optimistic updates need `cancelQueries`, snapshot, rollback in `onError` and `invalidateQueries` in `onSettled`.
- Render every async view with loading (size-matched skeleton), empty, error with retry, and refresh states; error boundary per route and risky widget.
- SSR: a QueryClient per request, `dehydrate`/`HydrationBoundary`, non-zero `staleTime` to avoid instant refetch.
- Client state ladder: local `useState`/`useReducer` -> lift -> context (low churn) -> small store with selectors (Zustand/Jotai/RTK); selectors always, `useShallow` for object results; per-request stores on the server.
- Shareable view state (filters, sort, page, tab, selected id) lives in the URL, parsed with defaults and validated; debounce typing; reset `page` when filters change.
- Persisted client state: versioned, migrated, schema-validated, non-sensitive only; no tokens in `localStorage`.
- `use(promise)`: create promises outside the consuming client component; wrap in `Suspense`; transitions keep old UI while new content suspends.
- Avoid waterfalls: start fetches high (loaders, parent), read low; parallelize with `Promise.all`/`useSuspenseQueries`.
- Test with a fresh QueryClient per test (`retry: false`) and MSW.
- Check library majors with `npm view <pkg> version` before copying snippets.

## Decision table
| Data | Home |
|---|---|
| API data | query library / loader |
| Filters, pagination | URL params |
| Ephemeral UI | local state |
| Cross-app UI flags | small store or context |
| Complex client workflow | Zustand/Jotai/RTK |

## References
| File | Read when |
|---|---|
| `references/tanstack-query.md` | keys, staleTime, mutations, optimistic updates, infinite lists, SSR hydration, testing |
| `references/client-state-url.md` | choosing/structuring stores, context limits, URL state, persistence |
| `references/use-suspense-errors.md` | `use()`, Suspense placement, streaming, error boundaries, root error callbacks |
