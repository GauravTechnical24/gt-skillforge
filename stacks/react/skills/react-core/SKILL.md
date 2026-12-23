---
name: react-core
description: Use for React 19 components and hooks: state, effects, Actions, forms, Suspense, Server Components basics, React Compiler, performance, testing.
---

# React 19

Baseline: React 19.2.x (19.3 features ship inside Next.js 16.4 / RN 0.88: verify before depending on them). See `references/versions.md`.

- Components are pure functions of props/state; no side effects, mutation or non-idempotent work during render.
- **State:** lift only as high as needed; derive values instead of syncing state; `useReducer` for multi-field transitions; context for rarely-changing values (split contexts, memoize value).
- **Effects are for synchronizing with external systems** (subscriptions, DOM APIs, timers), not for deriving state or fetching in new code. Always clean up. `useEffectEvent` (19.2) for non-reactive callbacks inside effects. Keys: stable ids, never array index for dynamic lists.
- **Data:** fetch in the framework (loaders/server components) or TanStack Query; `use(promise)` with `Suspense` + error boundaries; avoid waterfalls.
- **Forms/Actions:** `<form action={fn}>`, `useActionState`, `useFormStatus`, `useOptimistic`; validate on the server too.
- **React Compiler 1.0** (stable): removes most manual `useMemo/useCallback/memo`; enable through the build plugin, fix `eslint-plugin-react-hooks` v6 violations first (it skips violating components). Don't add memoization speculatively.
- `<Activity>` (19.2) to hide UI while preserving state; `ref` as a normal prop (no `forwardRef` in new code).
- **Server Components:** default on the server; add `"use client"` only for interactivity/browser APIs; never import server-only code or secrets into client modules (`server-only` package); props crossing the boundary must be serializable.
- Accessibility: semantic HTML, labels, keyboard use; test with React Testing Library and an axe check. Patch React/RSC packages promptly: 2025-2026 had RSC security advisories.
