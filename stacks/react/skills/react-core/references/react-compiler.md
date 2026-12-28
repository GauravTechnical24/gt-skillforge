# React Compiler 1.0: setup, rules, debugging
Read when: enabling the Compiler, migrating off manual `useMemo/useCallback/memo`, fixing "component skipped" lint violations, or debugging compiler output.
Targets: React Compiler 1.0 (stable 2025-10-07), React 19 (also 17/18 with `react-compiler-runtime`: verify), `eslint-plugin-react-hooks` v6+, Vite 8 + `@vitejs/plugin-react` v6, Next.js 16 (`reactCompiler` option). Verify option names against react.dev/learn/react-compiler.

## What it does
Build-time Babel plugin that auto-memoizes components and hooks (values, JSX, callbacks) at finer granularity than manual hooks, including after early returns/conditions. It only transforms code that follows the Rules of React; components that violate them are **skipped silently** (the app still works, unoptimized).

## Enable
| Tooling | Setup |
|---|---|
| Next.js 16 | `next.config.ts`: `reactCompiler: true` (needs `babel-plugin-react-compiler` installed; builds are slower since it uses Babel) |
| Vite 8 + plugin-react v6 | plugin-react v6 uses Oxc for Refresh and no Babel; use the `reactCompilerPreset` helper with `@rolldown/plugin-babel` (from the Vite 8 announcement; check the plugin README for exact usage: verify) |
| Vite + plugin-react v5 (Babel) | `react({ babel: { plugins: ["babel-plugin-react-compiler"] } })` |
| Others | `babel-plugin-react-compiler` must run **first** in the Babel plugin list |
```bash
npm i -D babel-plugin-react-compiler eslint-plugin-react-hooks@latest
npx react-compiler-healthcheck        # estimate coverage on an existing codebase (verify command name)
```
Incremental adoption: `compilationMode: "annotation"` and opt components in with a `"use memo"` directive; or compile everything and opt out a file/function with `"use no memo"` (temporary escape hatch with a ticket). `target: "18"` plus runtime package for React 17/18.

## Lint first
`eslint-plugin-react-hooks` v6 `recommended` flat preset includes compiler-powered rules (purity, refs during render, set-state-in-render/effect, immutability). Fix these before enabling the compiler; each violation marks a component as skipped.
```js
import reactHooks from "eslint-plugin-react-hooks";
export default [reactHooks.configs.flat.recommended];     // exact export name varies by version: verify
```

## Rules of React the compiler relies on
- Components/hooks are pure: same inputs -> same output; no writes to props/state/context/refs during render; no mutation of values after they are passed to JSX or hooks.
- No reading/writing `ref.current` in render.
- Only call hooks at the top level.
- Don't mutate module-level variables during render; no side effects in render.
- Immutable updates (`setItems([...items, x])`).
Patterns that break it: mutating a prop array in place, memoizing on mutable objects (`window`, class instances), conditional hooks, reading `Date.now()`/`Math.random()` in render for output.

## What to do with existing memoization
- Leave existing `useMemo/useCallback/React.memo` in place when migrating (removing can change behavior of effect dependencies); remove gradually after verifying with the Profiler.
- New code: don't add them speculatively. Keep `useMemo` for (a) values that are effect dependencies where identity must be controlled, (b) genuinely expensive calculations the compiler can't see through, (c) non-React memoization needs (e.g. stable identity for external libraries).
- `useCallback` for functions passed to non-React consumers that compare identity.

## Verify it works
1. React DevTools: compiled components show a "Memo ✨" badge.
2. Profiler: fewer commits/renders on interactions vs. baseline (record both).
3. Check bundle: small runtime import `react/compiler-runtime` (`c()` cache helper).
4. Playground: playground link at react.dev for inspecting output; Babel debugging via `panicThreshold: "all_errors"` in config to surface bailouts in CI (option name: verify).
```ts
// babel plugin options (shape: verify)
{ compilationMode: "infer" /* default */, panicThreshold: "none", target: "19" }
```

## Interaction with libraries
Libraries that return unstable references or use mutable observables (MobX observers, some form libraries with mutable proxies) may misbehave or be skipped: test them. TanStack Query, Zustand selectors, Redux Toolkit work normally. React Hook Form `watch()` returns values from a mutable store: known incompatibility reports exist, prefer `useWatch`/`subscribe` (verify current status).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| No perf change | components skipped | read lint violations; fix purity issues |
| Stale UI after enabling | component mutates data in render, previously masked | make updates immutable |
| Effect fires more/less than before | removed manual `useMemo` that controlled dep identity | restore memo or restructure effect |
| Build time grew | Babel in the pipeline (Next/Vite 7) | accept, or `annotation` mode, or Oxc/SWC-based plugin when available (verify) |
| Third-party component not re-rendering | mutable data source | wrap with `useSyncExternalStore`, or `"use no memo"` on that component |
| Dev warnings from compiler | `panicThreshold` too strict | set deliberately per CI vs local |

## Checklist
- [ ] Hooks lint (v6 recommended) clean before enabling
- [ ] Healthcheck/DevTools badge confirms coverage on hot components
- [ ] Before/after Profiler numbers recorded
- [ ] Escape hatches (`"use no memo"`) tracked with tickets
- [ ] No speculative new `useMemo/useCallback/memo`
