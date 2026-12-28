# React rendering performance and profiling
Read when: a React UI is slow (typing lag, slow lists, janky transitions), you need to profile renders, or are deciding on memoization, virtualization or concurrent features.
Targets: React 19.2 with React Compiler 1.0, React DevTools Profiler, Chrome Performance panel, INP target <= 200 ms.

## Method
1. Reproduce with a **production build** (dev mode is 2-10x slower, StrictMode double-renders).
2. Measure: React DevTools Profiler (record the interaction; "why did this render" option enabled) + Chrome Performance (CPU 4x throttle) + INP attribution (`web-vitals/attribution`).
3. Find: which components render, how often, how long; is it render cost, commit/layout cost, or non-React work (JSON parse, layout thrash, third party)?
4. Fix the cheapest cause first; re-measure; stop at target.

## Cause -> fix table
| Cause | Fix |
|---|---|
| State too high: whole tree re-renders per keystroke | move state down / split component / uncontrolled input / `useDeferredValue` |
| Context value changes often | split contexts; store with selectors; move to `useSyncExternalStore`-based store |
| Expensive child under frequent parent updates | React Compiler (auto) / `memo` + stable props (if no compiler) |
| Long list (>200 rows) | virtualize: `@tanstack/react-virtual`; or paginate; `content-visibility: auto` for simple lists |
| Slow derived computation each render | memoize with compiler/`useMemo` after confirming in profiler; or compute server-side |
| Big component trees mount at once | `Suspense` + lazy chunks; `<Activity>` to prerender hidden UI at low priority |
| Heavy input handling (search filter) | `useTransition`/`useDeferredValue`; debounce network |
| Layout thrash in effects | batch DOM reads/writes; `useLayoutEffect` only when necessary |
| Large JSON in state | normalise; keep immutable; avoid deep clones per update |
| Animations via state | CSS/WAAPI/`transform`; not per-frame `setState` |
| Re-render storm from subscription | throttle updates, batch with `startTransition`, `useSyncExternalStore` with stable snapshots |

## Memoization policy
With the Compiler enabled: write plain code; keep legacy `memo/useMemo/useCallback` until verified removable; add manual memo only for effect-dependency identity or proven hotspots. Without the Compiler: `memo` leaf components that receive stable props, `useMemo` for expensive derivations, `useCallback` for handlers passed to memoized children. Never memoize everything; memo has cost and fails when props are new objects each render.

## Concurrent features
```tsx
const [query, setQuery] = useState(""); const deferred = useDeferredValue(query);
<input value={query} onChange={(e) => setQuery(e.target.value)} />
<Results query={deferred} />                 // Results wrapped in memo/compiled so stale value skips re-render
const [isPending, startTransition] = useTransition();
startTransition(() => setTab(next));         // keeps current UI responsive while next tab renders
```
Transitions don't make slow renders fast: they keep input responsive. Reduce render work too.

## Lists
Stable keys; keep row components small and memoized; avoid inline object/array props to memoized rows (compiler fixes); virtualize with measured/estimated sizes and `overscan`; avoid `index` keys on reorderable lists; window scroll restoration; `contain: content` per row for paint isolation.

## Images, fonts, third parties (React specific)
Use framework image components or `loading="lazy"` `decoding="async"` with dimensions; avoid rendering offscreen carousels eagerly; third-party scripts in `useEffect` after interaction or via framework script components (`strategy`).

## Hydration cost
Smaller client bundles (server components), delay non-critical hydration: lazy-load below-the-fold interactive widgets behind `Suspense` (selective hydration prioritises interacted parts); avoid giant JSON blobs in HTML; avoid rendering different markup client vs server.

## Tooling
- DevTools Profiler: flamegraph/ranked, "Highlight updates when components render".
- `why-did-you-render` (dev) for noisy cases (verify React 19 compatibility).
- React Scan (`react-scan`) for quick visual render counts (dev tool).
- Chrome Performance: look for Long Tasks, "Recalculate Style/Layout", scripting vs rendering time; Long Animation Frames for INP.
- React Performance Tracks (19.2) in Chrome DevTools Performance panel show scheduler/component timings (verify setup flags).
- Lighthouse/CrUX for field outcomes; `<Profiler onRender>` only for temporary instrumentation.

## Anti-patterns
`useEffect` to sync state (extra render per change); creating components inside components; `JSON.parse(JSON.stringify())` per render; large objects in context; storing derived data in state; `key={Math.random()}`; premature `memo`.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Fast in dev-tools off, slow in dev | dev build/StrictMode | measure production |
| `memo` has no effect | new object/function props each render | stabilise or use Compiler |
| Typing lag only in large forms | controlled fields re-render whole form | uncontrolled/RHF, split fields |
| Scroll jank in virtual list | variable heights unmeasured | dynamic measurement, fixed estimates |
| Transition never finishes pending | suspended data without boundary | add `Suspense` near consumer |
| INP bad after route change | huge hydration/mount | split, lazy, defer |

## Checklist
- [ ] Profiled a production build with throttling; baseline numbers saved
- [ ] State colocated; contexts split; lists virtualized past ~200 rows
- [ ] Transitions/deferred values for expensive updates
- [ ] Manual memoization only where measured (Compiler on)
- [ ] After-fix measurements recorded
