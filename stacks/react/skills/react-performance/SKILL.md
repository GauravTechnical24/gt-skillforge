---
name: react-performance
description: Use when a React app is slow or heavy: profiling renders, INP and typing lag, memoization with the Compiler, virtualization, transitions, bundle size, code splitting and hydration cost.
---

# React performance

## Quick rules
- Measure a production build with CPU throttling: React DevTools Profiler + Chrome Performance + INP attribution; save baseline numbers; stop at the target.
- Cheapest fixes first: colocate/lower state, split contexts, uncontrolled inputs, then transitions, then memoization.
- With the React Compiler on, write plain code; keep legacy memoization until verified removable; add manual `useMemo/useCallback/memo` only for effect-dependency identity or profiled hotspots.
- `useTransition`/`useDeferredValue` keep input responsive for expensive updates; they do not make slow renders fast.
- Virtualize lists beyond ~200 rows (`@tanstack/react-virtual`); stable keys; small memoized row components.
- Never animate with per-frame `setState`; use CSS/WAAPI `transform`/`opacity`.
- Keep high-frequency values (pointer, scroll) out of React state: refs, CSS variables or throttled stores.
- Bundle: analyze first; route-level lazy loading, then heavy widgets (editors, charts, maps) on visibility or intent; per-icon imports; no full lodash/moment; drop polyfills.
- Move heavy transforms and libraries to Server Components so they never ship; avoid huge props to client components.
- Avoid loading waterfalls: start data fetching in loaders in parallel with chunk loading.
- LCP image prioritized, never lazy; fonts self-hosted with `font-display: swap`.
- Handle chunk-load errors after deploys with a one-time reload and keep previous assets available.
- Enforce size budgets (~170 KB initial JS per route) and Lighthouse CI; monitor Web Vitals by route in the field.
- Don't define components inside components; no `key={Math.random()}`; don't store derived data in state.

## Triage table
| Symptom | First look |
|---|---|
| Typing lag | state too high, controlled form re-rendering, expensive child |
| Slow list | no virtualization, unstable keys, heavy rows |
| Slow route load | bundle size, waterfalls, hydration |
| Janky animation | state-driven animation, layout thrash |

## References
| File | Read when |
|---|---|
| `references/rendering-profiling.md` | profiling method, cause-to-fix table, memoization policy, transitions, lists |
| `references/bundle-loading-hydration.md` | bundle analysis, code splitting, dependency hygiene, hydration, delivery, budgets |
