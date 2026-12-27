# Riverpod 3 core patterns

Read when: writing or reviewing providers/notifiers, choosing codegen vs manual, or upgrading from Riverpod 2.
Targets: flutter_riverpod 3.x (3.4.1 seen 2026-07), riverpod_annotation 4.x, riverpod_generator, Dart 3.14. Package versions: run `flutter pub add` (verify current).

## Setup

```
flutter pub add flutter_riverpod riverpod_annotation
flutter pub add dev:riverpod_generator dev:build_runner dev:custom_lint dev:riverpod_lint
```
`analysis_options.yaml` (verify plugin wiring for your riverpod_lint version): enable `riverpod_lint` through the analyzer plugin config shown in its README.

```dart
void main() => runApp(const ProviderScope(child: App()));
```
Create `ProviderScope` once at the root. In tests/flavors pass `overrides:`.

## Provider kinds (codegen)

```dart
part 'todo_providers.g.dart';

@riverpod
TodoRepository todoRepository(Ref ref) => TodoRepository(ref.watch(apiClientProvider));

@riverpod
Future<List<Todo>> todos(Ref ref) => ref.watch(todoRepositoryProvider).list();

@riverpod
class TodoFilter extends _$TodoFilter {          // sync Notifier
  @override
  Filter build() => Filter.all;
  void set(Filter f) => state = f;
}

@riverpod
class TodoList extends _$TodoList {              // AsyncNotifier
  @override
  Future<List<Todo>> build() => ref.watch(todoRepositoryProvider).list();

  Future<void> add(String title) async {
    final repo = ref.read(todoRepositoryProvider);
    final created = await repo.create(title);
    if (!ref.mounted) return;
    state = AsyncData([...?state.value, created]);
  }
}

@riverpod
Future<Todo> todoDetail(Ref ref, String id) =>   // family via parameters
    ref.watch(todoRepositoryProvider).get(id);
```
Generated names: `todosProvider`, `todoListProvider`, `todoDetailProvider(id)`. Default is auto-dispose; opt out with `@Riverpod(keepAlive: true)`.

## Same without codegen

```dart
final todoRepositoryProvider = Provider<TodoRepository>(
    (ref) => TodoRepository(ref.watch(apiClientProvider)));

final todoListProvider =
    AsyncNotifierProvider<TodoList, List<Todo>>(TodoList.new);

class TodoList extends AsyncNotifier<List<Todo>> {
  @override
  Future<List<Todo>> build() => ref.watch(todoRepositoryProvider).list();
}

// Family: argument goes through the constructor in 3.x (no build parameter)
final todoDetailProvider = AsyncNotifierProvider.family<TodoDetail, Todo, String>(TodoDetail.new);
class TodoDetail extends AsyncNotifier<Todo> {
  TodoDetail(this.id);
  final String id;
  @override
  Future<Todo> build() => ref.watch(todoRepositoryProvider).get(id);
}
```
`AutoDispose*` and `Family*` base classes are gone; auto-dispose variants are `NotifierProvider.autoDispose`.

## Codegen vs manual

| | Codegen | Manual |
|---|---|---|
| Families | plain parameters, any number, named | single argument (use a record or class) |
| Boilerplate | low; needs build_runner | low in 3.x for simple cases |
| CI | must run generator or commit `.g.dart` | none |
| Lint support | riverpod_lint rules target both | |
Pick one per repo. Do not hand-edit `*.g.dart`.

## Consuming

```dart
class TodoScreen extends ConsumerWidget {
  const TodoScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    ref.listen(todoListProvider, (prev, next) {
      if (next case AsyncError(:final error) when !next.isLoading) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('$error')));
      }
    });
    final todos = ref.watch(todoListProvider);
    return switch (todos) {
      AsyncData(:final value) => TodoListView(todos: value),
      AsyncError(:final error) => ErrorView(error: error, onRetry: () => ref.invalidate(todoListProvider)),
      _ => const Center(child: CircularProgressIndicator()),
    };
  }
}
```
- `ConsumerStatefulWidget` when you need `initState`; read in `initState` with `ref.read`, listen with `ref.listenManual`.
- `Consumer` builder to scope rebuilds. `select`: `ref.watch(userProvider.select((u) => u.name))`.
- `ref.invalidate(p)` re-creates lazily; `ref.refresh(p)` re-creates now and returns the value.

## Lifecycle

| Tool | Use |
|---|---|
| `ref.onDispose` | cancel timers/subscriptions/CancelToken |
| `ref.keepAlive()` | conditional keep alive (cache for N minutes after success) |
| `ref.onCancel` / `onResume` | pause work when last listener leaves (paused providers resume) |
| `ref.mounted` | guard after `await` |
| `ref.listenSelf` | react to own state changes (inside Notifier) |

```dart
@riverpod
Future<Profile> profile(Ref ref) async {
  final cancel = CancelToken();
  ref.onDispose(cancel.cancel);
  final link = ref.keepAlive();
  final t = Timer(const Duration(minutes: 5), link.close);
  ref.onDispose(t.cancel);
  return ref.watch(apiProvider).profile(cancelToken: cancel);
}
```

## 3.x behavior changes to remember

- Auto-retry: failed providers retry (up to 10, backoff). Configure: `ProviderScope(retry: (count, error) => count < 3 && error is IOException ? Duration(seconds: 1 << count) : null, child: ...)`. `Error`s and `ProviderException` are not retried. Mutations never retry.
- Out-of-view providers pause (listeners in non-visible routes with `TickerMode` off). Wrap in `TickerMode(enabled: true, ...)` to keep alive.
- `Ref` use after dispose throws; guard with `ref.mounted`.
- `==` filtering for every provider: use immutable value types (freezed, records, `Equatable`) or override `updateShouldNotify` in the Notifier.
- Reading a failed provider throws `ProviderException`; catch it and inspect `.exception`.
- `ProviderObserver` signatures take `ProviderObserverContext` (`context.provider`, `context.container`).
- Legacy: `import 'package:flutter_riverpod/legacy.dart';` for `StateProvider`/`StateNotifierProvider`/`ChangeNotifierProvider`.

## Observer (logging/telemetry)

```dart
final class AppObserver extends ProviderObserver {
  @override
  void providerDidFail(ProviderObserverContext c, Object error, StackTrace st) =>
      log.severe('provider ${c.provider.name ?? c.provider.runtimeType} failed', error, st);
}
// ProviderScope(observers: [AppObserver()], child: ...)
```
Signatures: verify against installed version.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `UnmountedRefException` | `state =` after await when disposed | `if (!ref.mounted) return;` and cancel work in `onDispose` |
| UI never updates | mutated list in place; `==` sees same instance | create new collections (`[...old, x]`) |
| Provider recreated each rebuild | `ref.watch` of a provider that watches changing params | pass stable keys; use `select` |
| Retries hammering a 4xx | default retry | `retry:` returning null for client errors |
| `ref.read` stale data | read in `build` | `watch` |
| Provider created in `build()` of widget | invalid | declare top-level, override in scope |
| State lost on route pop | autoDispose | `keepAlive: true` or hoist provider above route |
| Test hits network | not overridden | override repository/client provider |

## Checklist

- [ ] No I/O or `ref.read` of mutable state in provider bodies except via `build`
- [ ] `ref.mounted` after awaits; `onDispose` for resources
- [ ] Immutable state with value equality
- [ ] `retry` policy set deliberately
- [ ] Repositories are providers, overridable in tests
- [ ] No `legacy.dart` imports in new code
