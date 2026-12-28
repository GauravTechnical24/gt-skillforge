# TanStack Query (React) patterns
Read when: fetching/caching server state in a client-rendered React app, writing mutations with optimistic updates, prefetching/SSR hydration, or tuning cache behaviour.
Targets: `@tanstack/react-query` v5 (verify with `npm view @tanstack/react-query version`). v5 API: single-object signatures, `isPending`/`isFetching`, `gcTime`, `useSuspenseQuery`.

## Setup
```tsx
const queryClient = new QueryClient({
  defaultOptions: { queries: { staleTime: 30_000, gcTime: 5 * 60_000, retry: (n, e) => n < 2 && !isClientError(e), refetchOnWindowFocus: true } },
});
<QueryClientProvider client={queryClient}><App /></QueryClientProvider>
```
Create the client once (module level or `useState(() => new QueryClient())`); in SSR create one per request. Add `@tanstack/react-query-devtools` in dev and `@tanstack/eslint-plugin-query`.

## Query keys and options factories
```ts
export const orderKeys = {
  all: ["orders"] as const,
  list: (f: OrderFilters) => [...orderKeys.all, "list", f] as const,
  detail: (id: string) => [...orderKeys.all, "detail", id] as const,
};
export const orderQueries = {
  detail: (id: string) => queryOptions({ queryKey: orderKeys.detail(id), queryFn: ({ signal }) => api.getOrder(id, { signal }), staleTime: 60_000 }),
};
const { data, isPending, error } = useQuery(orderQueries.detail(id));
queryClient.prefetchQuery(orderQueries.detail(id));       // same options object everywhere
```
Keys include **every input** of the query function; hierarchical so `invalidateQueries({ queryKey: orderKeys.all })` hits all. Pass `signal` to `fetch` for cancellation. Throw on non-2xx so errors surface.

## States and UX
| Flag | Meaning |
|---|---|
| `isPending` | no data yet (first load) |
| `isFetching` | any request in flight (background refresh) |
| `isError` / `error` | last fetch failed (data may still be stale-cached) |
| `isPlaceholderData` | showing placeholder |
Render: pending -> skeleton; error -> message + `refetch`; success -> data with subtle refresh indicator when `isFetching`. `placeholderData: keepPreviousData` for paginated lists. `select` for derived/narrowed data (memoized by reference). `enabled: !!id` for dependent queries (or pass `skipToken`).

## staleTime and gcTime
`staleTime` = how long data is considered fresh (no refetch on mount/focus). Default 0 causes refetch storms: set per resource (static reference data: `Infinity`; dashboards: 15-60 s). `gcTime` = how long unused cache is kept.

## Mutations with invalidation
```ts
const qc = useQueryClient();
const create = useMutation({
  mutationFn: (input: NewOrder) => api.createOrder(input),
  onSuccess: (order) => { qc.setQueryData(orderKeys.detail(order.id), order); return qc.invalidateQueries({ queryKey: orderKeys.all }); },
});
create.mutate(values, { onError: (e) => toast(e.message) });
```
Return the invalidation promise from callbacks to keep `isPending` until refetch ends.

## Optimistic updates (cache-based)
```ts
useMutation({
  mutationFn: api.toggleTodo,
  onMutate: async (id, ctx) => {
    await qc.cancelQueries({ queryKey: todoKeys.list });
    const prev = qc.getQueryData<Todo[]>(todoKeys.list);
    qc.setQueryData<Todo[]>(todoKeys.list, (old) => old?.map((t) => t.id === id ? { ...t, done: !t.done } : t));
    return { prev };
  },
  onError: (_e, _id, ctx) => qc.setQueryData(todoKeys.list, ctx?.prev),     // rollback
  onSettled: () => qc.invalidateQueries({ queryKey: todoKeys.list }),       // reconcile with server
});
```
Alternative: render pending variables via `useMutationState`/`mutation.variables` without touching cache (simpler, no rollback). `onMutate` arg lists differ slightly across v5 minors: verify.

## Infinite and paginated
`useInfiniteQuery({ queryKey, queryFn: ({ pageParam }) => ..., initialPageParam: null, getNextPageParam: (last) => last.nextCursor })`; flatten `data.pages`; use IntersectionObserver for "load more"; set `maxPages` for long feeds. Prefer cursor pagination.

## Suspense mode
`useSuspenseQuery(options)` returns non-undefined `data`; wrap in `<Suspense>` + error boundary (`QueryErrorResetBoundary` + `useQueryErrorResetBoundary` for retry). Avoid waterfalls: hoist `useSuspenseQueries`/prefetch in route loaders.

## Prefetch and SSR hydration
Router loader: `await queryClient.ensureQueryData(orderQueries.detail(id))` then component reads with `useSuspenseQuery`. For SSR frameworks (Next/Start/RR): `dehydrate(queryClient)` on server -> `<HydrationBoundary state>` on client; set a non-zero `staleTime` so the client doesn't immediately refetch. In Next App Router you can prefetch in a Server Component and pass the dehydrated state (see library docs: verify package `@tanstack/react-query-next-experimental`/streaming support status).

## Persistence and offline
`@tanstack/query-sync-storage-persister`/`persistQueryClient` (IndexedDB via `idb-keyval` for size) with a `buster` string tied to app version; `networkMode` controls offline behaviour; paused mutations resume on reconnect (`resumePausedMutations`).

## Error handling
Global: `new QueryCache({ onError })` for toasts on background refetch failures (`query.state.data !== undefined`). Typed errors: `throw new ApiError(status, code)`; `retry` only for network/5xx/429; never retry 4xx. Auth expiry: refresh token in the fetch wrapper once, else redirect.

## Testing
Create a fresh `QueryClient` per test with `retry: false, gcTime: Infinity`; wrap with provider; mock network with MSW; `await screen.findBy...`.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Refetches constantly | `staleTime: 0` default + focus/mount | set `staleTime` |
| Data not updating after mutation | key mismatch | key factories; invalidate by prefix |
| Stale optimistic UI | no `onSettled` invalidate | always reconcile |
| Query runs with undefined id | no `enabled` | `enabled`/`skipToken` |
| Cache shared across users in SSR | module-level client on server | per-request client |
| Copying `data` to `useState` | desync | use `data` directly; derive |
| Unbounded memory | infinite query w/o `maxPages` | cap pages; `gcTime` |

## Checklist
- [ ] Key factories + `queryOptions`; all inputs in keys; `signal` passed
- [ ] `staleTime` chosen per resource
- [ ] Mutations invalidate or set cache; optimistic with rollback + settle
- [ ] Error/loading/empty states; boundaries for suspense mode
- [ ] Per-request client in SSR
