---
name: react-core
description: Use for React 19.2 components and hooks: state placement, effects and useEffectEvent, Server vs Client Components, Actions, Suspense, React Compiler 1.0 setup and rules.
---

# React 19

Baseline: React 19.2.x with React Compiler 1.0. 19.3 features ship inside some frameworks: verify before depending on them (`references/versions.md`).

## Quick rules
- Components are pure: no mutation, side effects or non-idempotent work (`Date.now()`, `Math.random()`) during render.
- Derive values instead of syncing state; reset with `key`; `useReducer` for multi-field transitions; server data belongs to a query library or loader, filters to the URL.
- Effects only synchronize with external systems (subscriptions, timers, DOM APIs); one purpose each, full dependency list, cleanup always. `useEffectEvent` (19.2) for non-reactive reads inside effects, never passed to children.
- External stores via `useSyncExternalStore`; browser values never read during render of SSR'd components.
- `ref` is a normal prop (no `forwardRef` in new code); context via `use(Ctx)`/`<Ctx value>`; stable ids with `useId`; keys are stable ids, not indexes.
- `use(promise)` needs a promise created outside the consuming client component, inside `Suspense` + an error boundary.
- Server Components by default; `"use client"` only on interactive leaves; props crossing the boundary are serializable DTOs without secrets; data modules import `server-only`.
- Every Server Function is a public endpoint: validate input, authenticate, authorize per resource.
- Transitions (`useTransition`, `useDeferredValue`) keep input responsive; `<Activity>` preserves hidden UI state.
- Forms: `<form action>`, `useActionState`, `useFormStatus` (inside the form), `useOptimistic` (see react-forms-ui).
- React Compiler: fix `eslint-plugin-react-hooks` v6 violations first (violating components are silently skipped), enable via the build plugin, keep legacy memoization until verified, no speculative `useMemo/useCallback/memo`.
- Patch React and RSC packages promptly: 2025-2026 had RSC security advisories.
- Never define components inside components; accessible semantic elements; tests per react-testing.

## Decision table
| Need | Use |
|---|---|
| Value from props/state | compute in render |
| Subscribe to browser/external source | `useSyncExternalStore` |
| Slow update, keep UI responsive | `useTransition` / `useDeferredValue` |
| Tab/wizard keeping state | `<Activity>` |
| Fetch data | framework loader/Server Component/query library |

## References
| File | Read when |
|---|---|
| `references/server-client-components.md` | placing `"use client"`/`"use server"`, props across the boundary, server-only code, hydration errors |
| `references/hooks-effects-state.md` | state placement, removing effects, `useEffectEvent`, stale closures, refs, context |
| `references/react-compiler.md` | enabling the Compiler, lint rules, opt-outs, verifying it works |
| `references/versions.md` | release dates and 19.3 status |
