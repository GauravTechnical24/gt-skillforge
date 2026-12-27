---
name: flutter-state
description: Use for Flutter state management: Riverpod 3 (Notifier, AsyncNotifier, codegen, mutations, retry, testing), Bloc/Cubit, choosing between them, and migrating from Riverpod 2, Provider or StateNotifier.
---

# Flutter State (Riverpod 3 default, Bloc supported)

Targets: flutter_riverpod 3.x (3.4.1 seen), riverpod_annotation 4.x, flutter_bloc 9.x. Keep the repo's existing choice; default to Riverpod for new client apps.

## Quick rules

- State is immutable; one source of truth per concern; UI reads state, never owns business logic.
- `ref.watch` in `build`, `ref.read` in callbacks/handlers, `ref.listen` for side effects (snackbar, navigation). Never `ref.read` in `build` to get reactive data.
- Prefer `Notifier` / `AsyncNotifier` (codegen `@riverpod` or manual). `StateProvider`, `StateNotifierProvider`, `ChangeNotifierProvider` live in `legacy.dart`: do not use in new code.
- Providers are pure descriptions: no I/O in the provider body besides what `build` returns; side effects go through notifier methods.
- Providers auto-retry failures (default 10 tries, exponential) in 3.x and pause when their widget is off-screen (`TickerMode`). Set `retry:` on `ProviderScope` to cap or disable (e.g. `retry: (_, __) => null`) for non-idempotent work.
- After any `await` in a notifier, check `ref.mounted` before `state =` (disposed Ref throws `UnmountedRefException`).
- Use `select` / `selectAsync` to narrow rebuilds; use `.family` (codegen: build parameters) for keyed data; `keepAlive` only for session-scoped data.
- Model async UI with `AsyncValue` pattern matching (`AsyncData`, `AsyncError`, `AsyncLoading`), keep previous data while refreshing (`value` / `isRefreshing`), never `.requireValue` in UI.
- Expose commands as notifier methods; for per-button pending/error state use `Mutation` (experimental in 3.x, verify) or a small `AsyncNotifier<void>`.
- Provider overrides in `ProviderScope`/`ProviderContainer` are the DI mechanism for tests and flavors; repositories are providers.
- Bloc: events in, states out, `sealed` events/states, `emit` only inside handlers, `droppable()`/`restartable()` transformers for taps/search; Cubit for simple cases.
- One state system per feature. Do not mix `setState` for shared state, Riverpod and Bloc in the same screen.
- `setState`/`ValueNotifier` are fine for ephemeral UI state (tab index, animation flag, text field focus).
- Test notifiers with `ProviderContainer.test(overrides: [...])` and fakes; widget tests use `ProviderScope(overrides: [...])`.

## Choose

| Need | Use |
|---|---|
| Sync derived/computed value | `Provider` / `@riverpod` function |
| Mutable sync state with methods | `Notifier` |
| Load from network/DB then mutate | `AsyncNotifier` |
| Live stream (DB watch, socket) | `StreamNotifier` / `@riverpod Stream` |
| Fire-once async read | `FutureProvider` / `@riverpod Future` |
| Ephemeral widget state | `StatefulWidget`, `ValueNotifier`, hooks (if repo uses them) |
| Existing event-sourced flows, audit trail, strict team conventions | Bloc |
| Tiny app, no codegen | manual `NotifierProvider(Foo.new)` |

## Riverpod 2 → 3 quick map

`AutoDispose*`/`Family*` classes removed (use `Notifier`, `AsyncNotifier`); `Ref` has no type argument; `ProviderRef`/`FutureProviderRef` gone; `StateProvider` family → `legacy.dart`; `ProviderObserver` callbacks take a `ProviderObserverContext`; all providers filter updates with `==`; errors surface as `ProviderException` when read directly.

## Commands

```
flutter pub add flutter_riverpod riverpod_annotation dev:riverpod_generator dev:build_runner
dart run build_runner watch --delete-conflicting-outputs
```

## References

| File | Read when |
|---|---|
| `references/riverpod-3-core.md` | writing providers/notifiers, codegen vs manual, families, lifecycle, retry, legacy migration |
| `references/riverpod-async-patterns.md` | loading/refresh/pagination/optimistic updates, mutations, streams, debouncing, side effects |
| `references/riverpod-testing.md` | unit/widget/integration tests, fakes, overrides, observers, goldens with providers |
| `references/bloc-patterns.md` | Bloc/Cubit structure, transformers, bloc_test, hydrated state, Bloc with repositories |
| `references/state-decision-and-migration.md` | picking an approach, migrating from Provider/StateNotifier/GetX/setState, anti-patterns |
