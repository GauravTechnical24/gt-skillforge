# `use()`, Suspense, streaming and error boundaries
Read when: loading data with Suspense, passing promises from server to client, designing loading/error UX per route, or handling errors in React 19.
Targets: React 19.2 (`use`, `Suspense`, `useTransition`, `onCaughtError`/`onUncaughtError` root options, `react-error-boundary` 5+: verify).

## `use()` rules
```tsx
function Comments({ commentsPromise }: { commentsPromise: Promise<Comment[]> }) {
  const comments = use(commentsPromise);          // suspends until resolved; rejects to nearest error boundary
  return <ul>{comments.map((c) => <li key={c.id}>{c.text}</li>)}</ul>;
}
// parent (server component): const p = getComments(id);  return <Suspense fallback={<Skeleton/>}><Comments commentsPromise={p}/></Suspense>
```
- `use` can be called conditionally/in loops (unlike hooks) but only during render of a component/hook.
- **Do not create the promise in the component that calls `use`** on the client: a new promise each render loops. Create it in a parent/server/loader, a cache (`cache()`, query library) or `useMemo`-stable resource.
- `use(Context)` reads context.
- Don't `use` a promise from `useEffect`/event handlers.

## Suspense boundaries design
| Placement | Effect |
|---|---|
| Route level | whole page skeleton while loading |
| Per section (feed, sidebar, comments) | progressive streaming; independent loading |
| Around client chunks (`React.lazy`) | code splitting |
Granularity: boundaries at meaningful layout seams with fallbacks that match final size (no layout shift). Siblings inside one boundary reveal together; use separate boundaries (or `<SuspenseList>`-like ordering via nesting) for staggered reveals.
Avoid waterfalls: kick off fetches high (route loader/parent) and read low. Nested components each awaiting sequentially serialize.

## Transitions keep old UI
```tsx
const [isPending, startTransition] = useTransition();
<button onClick={() => startTransition(() => setTab("billing"))}>…</button>     // current tab stays visible while new content suspends
```
Without a transition, a suspending update shows the fallback again. Router navigations are transitions already in modern routers. `useDeferredValue(query)` for search results that suspend.

## Streaming SSR
`renderToPipeableStream`/`renderToReadableStream` (frameworks wrap this): shell flushes immediately, suspended boundaries stream in later. Put anything critical for LCP outside suspended boundaries (or ensure its data is fast). Bots: frameworks can wait for all (`allReady`) for crawlers: verify your framework's config.

## Error boundaries
React has no hooks for them; use class boundaries or `react-error-boundary`.
```tsx
import { ErrorBoundary } from "react-error-boundary";
<ErrorBoundary
  fallbackRender={({ error, resetErrorBoundary }) => (
    <div role="alert"><p>Couldn't load comments.</p><button onClick={resetErrorBoundary}>Retry</button></div>
  )}
  onError={(e, info) => report(e, info.componentStack)}
  resetKeys={[postId]}
>
  <Suspense fallback={<Skeleton/>}><Comments postId={postId} /></Suspense>
</ErrorBoundary>
```
- Catch: render/lifecycle/constructor errors in descendants. Don't catch: event handlers, async code outside render, SSR errors outside boundaries, errors in the boundary itself. Handle those with try/catch -> state, or rethrow in render: `setState(() => { throw err })`.
- Place boundaries per route and around risky/third-party widgets; always offer retry; reset on key change.
- Framework conventions: Next `error.tsx`/`global-error.tsx`, React Router `ErrorBoundary` export, TanStack `errorComponent`.
- React 19 root options: `createRoot(el, { onCaughtError, onUncaughtError, onRecoverableError })` for central logging (Sentry).
- Query libraries: reset on retry (`QueryErrorResetBoundary`).

## Loading and empty UX
Skeleton matches layout; delay spinners ~150-300 ms to avoid flicker (`useDeferredValue`/CSS delay); `aria-busy` on regions; announce completion only when meaningful. Empty states describe and offer an action. Distinguish offline/timeouts/permission errors with specific messages.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Infinite suspend loop | promise created during render in client component | create above/cached |
| Fallback flashes on every update | update not in a transition | `startTransition`/`useDeferredValue` |
| Error crashes whole app | no boundary near risky UI | route + widget boundaries |
| Error boundary never triggers | error in event handler/async | explicit try/catch, throw in state setter |
| Layout jump when content streams in | fallback size differs | match dimensions |
| Hydration error after streaming | non-deterministic render | consistent server/client output |

## Checklist
- [ ] Promises created outside the consuming component
- [ ] Suspense at layout seams with size-matched fallbacks; transitions for user-triggered updates
- [ ] Error boundaries per route/widget with retry and logging
- [ ] Root-level error callbacks wired to monitoring
