# Worked example: "Favorites" feature end to end

Read when: you need a concrete vertical slice to copy: entity → repository → controller → UI → tests, with optimistic update.
Targets: Flutter 3.50, Riverpod 3 (codegen), Drift or any local store (abstracted), dio. Imports via `material_ui` (verify). Adapt names to the repo's existing feature pattern first.

## Request (filled intake)

```
Objective: user can favorite/unfavorite an item from list and detail; favorites tab lists them; works offline.
Acceptance: toggle reflects instantly; failure rolls back with message; favorites survive restart; sync when online.
Constraints: no API contract changes (PUT/DELETE /v1/favorites/{itemId}); adaptive layout; a11y labels.
Not doing: sharing favorites, folders.
```

## Plan (files)

```
features/favorites/domain/favorite.dart, favorites_repository.dart
features/favorites/data/favorites_api.dart, favorites_repository_impl.dart, favorites_providers.dart
features/favorites/presentation/favorites_controller.dart, favorites_screen.dart, favorite_button.dart
test/features/favorites/… (repository, controller, widget)
```
Touch existing: items list tile (add `FavoriteButton`), router (favorites branch).

## Domain

```dart
abstract interface class FavoritesRepository {
  Stream<Set<String>> watchIds();                 // ids only: cheap for list badges
  Stream<List<Item>> watchItems();                // favorites tab
  Future<void> setFavorite(String itemId, {required bool value});
}
```

## Data (local first, then network)

```dart
class FavoritesRepositoryImpl implements FavoritesRepository {
  FavoritesRepositoryImpl(this._dao, this._api, this._outbox);
  @override Stream<Set<String>> watchIds() => _dao.watchIds().map((l) => l.toSet());
  @override Stream<List<Item>> watchItems() => _dao.watchItems().map((r) => r.map((e) => e.toEntity()).toList());

  @override
  Future<void> setFavorite(String itemId, {required bool value}) async {
    await _dao.setFavorite(itemId, value);                           // UI updates immediately via stream
    try {
      value ? await _api.add(itemId) : await _api.remove(itemId);    // PUT / DELETE are idempotent
    } on NetworkFailure { await _outbox.enqueue(FavoriteOp(itemId, value)); }   // queue; no rollback offline
    on Failure { await _dao.setFavorite(itemId, !value); rethrow; }   // server said no: roll back
  }
}
```

## Presentation

```dart
@riverpod
Stream<Set<String>> favoriteIds(Ref ref) => ref.watch(favoritesRepositoryProvider).watchIds();

@riverpod
class FavoriteToggle extends _$FavoriteToggle {
  @override FutureOr<void> build(String itemId) {}                 // per-item pending/error
  Future<void> toggle(bool current) async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(() => ref.read(favoritesRepositoryProvider).setFavorite(arg, value: !current));
  }
}

class FavoriteButton extends ConsumerWidget {
  const FavoriteButton({super.key, required this.itemId});
  final String itemId;
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final isFav = ref.watch(favoriteIdsProvider.select((a) => a.value?.contains(itemId) ?? false));
    ref.listen(favoriteToggleProvider(itemId), (_, s) {
      if (s is AsyncError) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(Failure.from(s.error).message(context.l10n))));
    });
    return IconButton(
      tooltip: isFav ? context.l10n.removeFromFavorites : context.l10n.addToFavorites,
      isSelected: isFav,
      icon: const Icon(Icons.favorite_border), selectedIcon: const Icon(Icons.favorite),
      onPressed: () => ref.read(favoriteToggleProvider(itemId).notifier).toggle(isFav),
    );
  }
}
```
Tooltip doubles as the accessibility label; 48dp target from `IconButton`.

## Favorites screen states

Loading skeleton, empty ("No favorites yet" + action to browse), data (adaptive: list on compact, grid ≥ medium), error with retry, offline banner (pending ops count from outbox).

## Tests

```dart
test('failure rolls back local state', () async {
  final api = FakeFavoritesApi()..failWith = const ForbiddenFailure();
  final repo = FavoritesRepositoryImpl(dao, api, outbox);
  await expectLater(repo.setFavorite('1', value: true), throwsA(isA<ForbiddenFailure>()));
  expect(await dao.isFavorite('1'), isFalse);
});
test('offline queues op and keeps favorite', () async {
  api.failWith = const NetworkFailure();
  await repo.setFavorite('1', value: true);
  expect(await dao.isFavorite('1'), isTrue);
  expect(await outbox.pending(), hasLength(1));
});
testWidgets('button toggles and announces', (t) async {
  await pumpApp(t, const FavoriteButton(itemId: '1'), overrides: [favoritesRepositoryProvider.overrideWithValue(fakeRepo)]);
  await t.tap(find.byTooltip('Add to favorites'));
  await t.pump();
  expect(find.byTooltip('Remove from favorites'), findsOneWidget);
});
```

## Report (final message shape)

```
Done: favorites toggle + tab, offline-safe.
Files: 9 new, 3 edited (list).
Criteria: instant toggle ✔, rollback on failure ✔, persists across restart ✔, sync when online ✔ (outbox drained in test).
Checks: dart format ✔, flutter analyze ✔, flutter test (24 passed).
Not verified: real-device TalkBack pass; backend idempotency under duplicate PUT.
```

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Heart flickers on toggle | UI waits for network | local write first, stream drives UI |
| Whole list rebuilds on one toggle | watching full set in each tile | `select(contains(id))` |
| Duplicate ops after reconnect | queue not coalesced | last-write-wins per itemId |
| Error shown twice | listener in tile and screen | one listener location |

## Checklist

- [ ] Optimistic with rollback and offline queue
- [ ] Narrow `select` in list items
- [ ] Tooltip/semantics, 48dp target
- [ ] Tests: success, rollback, offline, widget
