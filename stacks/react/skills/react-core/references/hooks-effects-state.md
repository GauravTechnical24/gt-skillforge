# Hooks, effects and state design
Read when: choosing where state lives, removing unnecessary effects, fixing stale closures/infinite loops, writing custom hooks, or using `useEffectEvent`, `useSyncExternalStore`, `useTransition`, `Activity`.
Targets: React 19.2 (`useEffectEvent`, `<Activity>` are 19.2). `eslint-plugin-react-hooks` v6+ (verify with `npm view eslint-plugin-react-hooks version`).

## Where does state go?
| Situation | Do |
|---|---|
| Value can be computed from props/state | compute during render (no state, no effect) |
| Expensive computation | compute in render; rely on React Compiler, or `useMemo` only if profiled |
| Reset state when a prop changes | give the component a `key={id}` |
| Adjust part of state on prop change | derive during render; or lift state; avoid effect |
| Several fields change together | `useReducer` or one state object |
| Shared by siblings | lift to nearest common parent |
| Shared across distant tree, rarely changing | context (split by concern) |
| Shared, frequently changing, selector needed | external store (Zustand/Jotai/Redux Toolkit) via `useSyncExternalStore` |
| Server data | query library or framework loader, not state |
| Filter/sort/tab/page | URL search params |
| Form fields | uncontrolled + `FormData`, or form library |

## You might not need an effect
| Anti-pattern | Instead |
|---|---|
| `useEffect(() => setFull(first + last), [first, last])` | `const full = first + last` |
| Effect to fetch on mount in new code | loader/Server Component/TanStack Query |
| Effect to notify parent after state change | call parent callback in the event handler |
| Effect resetting state on id change | `key` |
| Effect to log analytics on click | event handler |
| Chain of effects each setting state | single reducer/event handler computing next state |
Effects are for synchronizing with external systems: subscriptions, timers, DOM APIs, non-React widgets, network streams. Each effect has one purpose, a complete dependency list (no lint suppression), and a cleanup.
```tsx
useEffect(() => {
  const ac = new AbortController();
  const ws = connect(roomId, { signal: ac.signal });
  return () => ac.abort();                    // runs on dependency change and unmount
}, [roomId]);
```
StrictMode runs mount -> cleanup -> mount in dev: if that breaks your effect, the cleanup is missing.

## `useEffectEvent` (19.2): non-reactive logic inside effects
```tsx
function Chat({ roomId, theme }: { roomId: string; theme: string }) {
  const onConnected = useEffectEvent(() => showToast("Connected", theme));   // reads latest theme
  useEffect(() => {
    const c = connect(roomId);
    c.on("connected", onConnected);
    return () => c.disconnect();
  }, [roomId]);                                // theme change does not reconnect; do NOT list the effect event
}
```
Only call Effect Events from inside effects (or other effect events); don't pass them to children or use for ordinary handlers.

## Stale closures and dependency loops
| Symptom | Cause | Fix |
|---|---|---|
| Handler sees old value | closure captured at an earlier render | updater form `setN(n => n + 1)`, read ref, or `useEffectEvent` |
| Effect runs every render | object/function created in render in deps | move inside effect, hoist constant, derive primitives |
| Infinite loop | setState in effect with changing dep | compute in render; restructure |
| `useCallback` everywhere | fear of re-renders | remove; Compiler/profiler decides |

## External stores
```tsx
const online = useSyncExternalStore(
  (cb) => { addEventListener("online", cb); addEventListener("offline", cb); return () => { removeEventListener("online", cb); removeEventListener("offline", cb); }; },
  () => navigator.onLine,            // client snapshot (must be stable between calls if unchanged)
  () => true,                        // server snapshot
);
```
Use for browser state (media queries, online status, storage) and third-party stores; avoid manual subscribe-in-effect + setState.

## Transitions, deferred values, Activity
- `useTransition`: mark non-urgent updates (`startTransition(() => setQuery(q))`) so typing stays responsive; `isPending` for inline feedback. Async functions inside transitions are supported in 19 (Actions).
- `useDeferredValue(value, initial?)`: lagging copy for expensive child renders; pair with `memo` or the Compiler.
- `<Activity mode={visible ? "visible" : "hidden"}>` (19.2): hides UI while preserving state and unmounting effects; good for tabs/wizards and pre-rendering likely next screens. Hidden content renders at low priority.

## Refs
`ref` is a normal prop in React 19 (`function Input({ ref, ...p }) { return <input ref={ref} {...p} /> }`); `forwardRef` unnecessary in new code. Ref callbacks can return a cleanup function. Use refs for DOM handles, timers, and values that must not trigger renders; don't read/write `ref.current` during render.

## Custom hooks
Name `useX`; return the smallest useful API (tuple for 1-2 values, object for more); take dependencies as arguments; no hidden global state; each hook does one job (`useDebouncedValue`, `useMediaQuery`, `useLocalStorage` via `useSyncExternalStore`). Don't wrap one `useState` for ceremony.

## Context
```tsx
const ThemeCtx = createContext<Theme | null>(null);
export const useTheme = () => { const v = use(ThemeCtx); if (!v) throw new Error("ThemeProvider missing"); return v; };
```
`use(Context)` can be called conditionally (unlike `useContext`). Provide a memoized value object (Compiler does it), keep high-churn values out of broad contexts, split state/dispatch contexts.

## Keys and lists
Stable unique ids; never `Math.random()` or index for reorderable lists; changing `key` remounts (feature for resets).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| State lost on re-render of parent | component defined inside another component | define at module level |
| Input loses focus on each keystroke | `key` changes or component recreated | stable key/definition |
| "Cannot update a component while rendering another" | setState during render of other component | move to event/effect |
| Effect fires twice in dev | StrictMode | add cleanup; not a bug to "fix" by removing StrictMode |
| Double fetch on mount | effect fetch w/o cancellation | query library or abort controller |
| Mutating state object | in-place `push`/assignment | immutable update; `useImmer` if complex |

## Checklist
- [ ] No state that could be derived; no effect that could be an event handler
- [ ] Every effect: single purpose, full deps, cleanup
- [ ] `useEffectEvent` only inside effects
- [ ] External subscriptions via `useSyncExternalStore`
- [ ] Reset via `key`, not effects
