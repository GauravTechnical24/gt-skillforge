# Riverpod async patterns

Read when: building loading/refresh/pagination/optimistic flows, submit buttons with pending state, streams, search debouncing, or side-effect handling.
Targets: flutter_riverpod 3.x, Dart 3.14. Mutations are experimental in 3.x (verify import path and API in the installed version).

## AsyncValue handling

| Goal | Code |
|---|---|
| Exhaustive UI | `switch (v) { AsyncData(:final value) => ..., AsyncError(:final error, :final stackTrace) => ..., AsyncLoading() => ... }` |
| Keep old data while refreshing | `v.value` is non-null during `isRefreshing`/`isReloading`; show `LinearProgressIndicator` when `v.isLoading && v.hasValue` |
| Show stale data on error | `v.hasValue && v.hasError` → banner + data |
| Await in code | `await ref.read(p.future)` (throws on error) |
| Narrow rebuild | `ref.watch(p.select((a) => a.value?.length))` or `selectAsync` |
| Guard errors in notifier | `state = await AsyncValue.guard(() => repo.load())` |

`when(skipLoadingOnRefresh: true, ...)` exists but pattern matching is clearer.

## Load + mutate list (AsyncNotifier)

```dart
@riverpod
class Notes extends _$Notes {
  @override
  Future<List<Note>> build() => ref.watch(noteRepoProvider).fetchAll();

  Future<void> refresh() async {
    state = const AsyncLoading<List<Note>>().copyWithPrevious(state);
    state = await AsyncValue.guard(ref.read(noteRepoProvider).fetchAll);
  }
}
```

## Optimistic update with rollback

```dart
Future<void> toggle(String id) async {
  final repo = ref.read(noteRepoProvider);
  final previous = state.requireValue;                 // only inside methods after data loaded
  state = AsyncData([for (final n in previous) n.id == id ? n.copyWith(done: !n.done) : n]);
  try {
    await repo.toggle(id);
  } catch (e, st) {
    if (!ref.mounted) return;
    state = AsyncData(previous);                       // rollback
    ref.read(uiEventsProvider.notifier).error(e);      // surface via listener, not here
  }
}
```
Use a request counter/ETag when responses can arrive out of order.

## Mutations (per-action pending/error state, experimental)

```dart
// import 'package:flutter_riverpod/experimental/mutation.dart';  (verify path)
final addNote = Mutation<Note>();

// in a widget
final state = ref.watch(addNote);                      // MutationIdle | Pending | Success | Error
FilledButton(
  onPressed: state is MutationPending
      ? null
      : () => addNote.run(ref, (tsx) async {
            final repo = tsx.get(noteRepoProvider);    // tx reads
            return repo.create(title);
          }),
  child: state is MutationPending ? const SmallSpinner() : const Text('Save'),
);
ref.listen(addNote, (_, s) { if (s is MutationError) showError(context, s); });
```
Fallback if the API is missing: `AsyncNotifier<void>` per command, `state = const AsyncLoading(); state = await AsyncValue.guard(...)`.

## Pagination (infinite scroll)

```dart
@freezed
abstract class Page with _$Page { const factory Page({required List<Item> items, String? cursor, @Default(false) bool loadingMore, Object? moreError}) = _Page; }

@riverpod
class Feed extends _$Feed {
  @override
  Future<Page> build() async {
    final r = await ref.watch(feedRepoProvider).page(null);
    return Page(items: r.items, cursor: r.next);
  }

  Future<void> loadMore() async {
    final cur = state.value;
    if (cur == null || cur.cursor == null || cur.loadingMore) return;
    state = AsyncData(cur.copyWith(loadingMore: true, moreError: null));
    try {
      final r = await ref.read(feedRepoProvider).page(cur.cursor);
      if (!ref.mounted) return;
      state = AsyncData(Page(items: [...cur.items, ...r.items], cursor: r.next));
    } catch (e) {
      if (!ref.mounted) return;
      state = AsyncData(cur.copyWith(loadingMore: false, moreError: e));
    }
  }
}
```
Trigger `loadMore` from `NotificationListener<ScrollNotification>` near `maxScrollExtent - 300` or a sentinel item in `ListView.builder`.

## Search with debounce and cancellation

```dart
@riverpod
Future<List<Result>> search(Ref ref, String query) async {
  if (query.length < 2) return const [];
  final cancel = CancelToken();
  ref.onDispose(cancel.cancel);
  await Future<void>.delayed(const Duration(milliseconds: 300));   // debounce: disposal cancels the wait
  if (cancel.isCancelled) throw StateError('cancelled');
  return ref.watch(apiProvider).search(query, cancelToken: cancel);
}
```
Because a new `query` disposes the old provider instance, the old delay result is discarded.

## Streams

```dart
@riverpod
Stream<List<Note>> notesStream(Ref ref) => ref.watch(noteDaoProvider).watchAll();   // Drift .watch()
```
Combine: `ref.watch(a.stream)` is legacy; prefer `ref.watch(aProvider)` plus `AsyncValue` composition (`a.whenData`, records `(a, b)`). Convert callbacks: `StreamController` closed in `onDispose`.

## Side effects (navigation, snackbars)

- `ref.listen` in `build` (auto-removed) or a `ConsumerStatefulWidget` + `ref.listenManual`.
- Emit one-shot events with state, not streams: store `Event? pending` and clear it via `consume()`; or route/snackbar directly from the `Mutation` result listener.
- Never navigate from inside a notifier (no `BuildContext`); expose result, let UI navigate.

## Combining providers

| Pattern | Code |
|---|---|
| Dependent async | `final u = await ref.watch(userProvider.future); return repo.load(u.id);` |
| Parallel | `await Future.wait([ref.watch(a.future), ref.watch(b.future)])` |
| Derived list | `@riverpod List<Todo> visible(Ref ref) { final f = ref.watch(todoFilterProvider); final t = ref.watch(todoListProvider).value ?? const []; ... }` |
| Reset on logout | watch `sessionProvider` inside user-scoped providers, or `ref.invalidate` them in logout |

## Timers/polling

```dart
@riverpod
Stream<Status> status(Ref ref) async* {
  while (true) { yield await ref.watch(apiProvider).status(); await Future<void>.delayed(const Duration(seconds: 15)); }
}
```
The loop ends when the provider is disposed/paused (3.x pauses off-screen providers).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Spinner flashes on refresh | `ref.invalidate` resets to loading | `copyWithPrevious` or keep `value` visible when `isLoading && hasValue` |
| Double submit | button not disabled | `Mutation` pending state or guard flag in notifier |
| Stale response overwrites newer | out-of-order futures | request id check, or let provider re-creation handle it |
| `requireValue` throws in UI | called while loading/error | pattern match instead |
| Snackbar shown twice | `ref.listen` registered in `initState` and `build` | one listener |
| Long task cancelled unexpectedly | auto-dispose after last listener left | `keepAlive` or hoist |

## Checklist

- [ ] Every async method sets state via `AsyncValue.guard` or explicit try/catch
- [ ] `ref.mounted` after await; resources in `onDispose`
- [ ] Optimistic updates have rollback and out-of-order protection
- [ ] Pending state per action, buttons disabled while pending
- [ ] Errors mapped to user messages in UI, not raw exceptions
