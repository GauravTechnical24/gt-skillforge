# Choosing and migrating state management

Read when: picking an approach for a new app/feature, migrating off Provider/StateNotifier/GetX/setState, or reviewing state-related anti-patterns.
Targets: Riverpod 3.x, Bloc 9.x, Flutter 3.50.

## Decision table

| Situation | Choose | Reason |
|---|---|---|
| New client app, small team, Serverpod/Laravel REST backend | Riverpod 3 + codegen | providers double as DI, async first-class, easy overrides |
| Team already fluent in event-driven, regulated audit | Bloc | explicit events, transformers, observability |
| Existing Provider/ChangeNotifier app, no time | keep; add Riverpod only for new features via `ProviderScope` next to `MultiProvider` | incremental |
| One-screen widget state | `setState`/`ValueNotifier`/`ValueListenableBuilder` | no framework needed |
| Cross-widget ephemeral (form wizard step) | scoped `Notifier` provider with autoDispose | dies with the flow |
| Server cache + invalidation | Riverpod async providers or a repository with Drift streams | single source of truth |
| Global config (theme mode, locale) | `Notifier` persisted via preferences repository | reactive + persisted |

## Anti-patterns

| Anti-pattern | Instead |
|---|---|
| Business logic in widgets/`build` | notifier or use case |
| `StateProvider<List<X>>` mutated from many places | `Notifier` with named methods |
| Global singletons (`GetIt`) mixed with providers | pick one DI; providers as composition root |
| Provider returning `BuildContext`-dependent value | pass values in, never context |
| Storing `AsyncValue` in widget `State` | watch provider in `build` |
| Catching errors in UI and swallowing | map to typed failure in repository; UI renders |
| One giant `AppState` | feature-scoped providers; compose with `select` |
| Rebuilding whole screen on every keystroke | local `TextEditingController`, update state on submit/debounce |
| Calling `ref.read(p.notifier).x()` in `build` | in `initState` via `ref.listenManual`, or provider `build` |

## Migrate StateNotifier → Notifier

```dart
// before (Riverpod 2)
class CounterNotifier extends StateNotifier<int> { CounterNotifier() : super(0); void inc() => state++; }
final counterProvider = StateNotifierProvider<CounterNotifier, int>((ref) => CounterNotifier());
// after (3.x)
class Counter extends Notifier<int> { @override int build() => 0; void inc() => state++; }
final counterProvider = NotifierProvider<Counter, int>(Counter.new);
```
Steps: replace constructor `super(initial)` with `build()`; replace `ref` constructor arg with the built-in `ref`; load-from-async becomes `AsyncNotifier.build`; run tests; delete `legacy.dart` import.

## Migrate Riverpod 2 → 3 checklist

1. Bump `flutter_riverpod`, `riverpod_annotation`, `riverpod_generator`, `riverpod_lint`; run `dart run build_runner build -d`.
2. Replace `XxxRef` parameter types (`FutureProviderRef<T>`) with `Ref`.
3. Replace `AutoDisposeNotifier`/`FamilyNotifier`/etc. with `Notifier`/`AsyncNotifier`/`StreamNotifier`; hand-written families take arg in constructor.
4. Move `StateProvider`/`StateNotifierProvider`/`ChangeNotifierProvider` imports to `legacy.dart`, then migrate them over time.
5. Update `ProviderObserver` signatures (`ProviderObserverContext`).
6. Add `ref.mounted` guards; review auto-retry (`retry:`) for non-idempotent calls.
7. Ensure state types implement `==` (records, freezed, Equatable) since updates are filtered by `==`.
8. Tests: override and listen as in `riverpod-testing`; catch `ProviderException` where tests expected raw exceptions.

## Migrate Provider (package) → Riverpod

| provider | riverpod |
|---|---|
| `ChangeNotifierProvider` + `notifyListeners` | `Notifier` with immutable state (or `legacy.dart` temporarily) |
| `context.watch<T>()` | `ref.watch(tProvider)` |
| `context.read<T>()` | `ref.read(tProvider)` |
| `ProxyProvider` | provider that `ref.watch`es another |
| `MultiProvider` | top-level providers + `ProviderScope` |
Do it feature by feature; bridge by reading old values via an override (`overrideWithValue(oldInstance)`) in `ProviderScope`.

## Migrate GetX / setState-heavy code

Extract logic to repository + notifier first; keep widgets; then swap `Obx` for `ConsumerWidget`. Replace `Get.to` navigation with go_router (see routing skill). Remove `GetxController` lifecycle hacks by using `ref.onDispose`.

## Bloc ↔ Riverpod

Only migrate when there is a reason (team, tooling). Keep event logs if auditability matters; mapping: event handler → notifier method; state class → same immutable class; `BlocListener` → `ref.listen`.

## Feature state shape template

```dart
@freezed
abstract class CheckoutState with _$CheckoutState {
  const factory CheckoutState({
    @Default(CartStatus.idle) CartStatus status,   // enum, not multiple booleans
    @Default([]) List<CartLine> lines,
    Failure? failure,
  }) = _CheckoutState;
}
```
One status enum beats `isLoading`+`isError`+`isDone` flags (impossible-state bugs).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Build errors after upgrade: `AutoDisposeNotifier` not found | removed in 3.x | use `Notifier` |
| Old `StateProvider` import errors | moved to legacy | import `legacy.dart` |
| Rebuilds stopped after upgrade | `==` filtering, mutated objects | immutable copies |
| Tests throw `ProviderException` | wrapped errors | match `.exception` |

## Checklist

- [ ] One state approach per feature, documented in an ADR
- [ ] Immutable states with `==`
- [ ] No leftover `legacy.dart` in new code
- [ ] Migration done feature-by-feature with tests green at each step
