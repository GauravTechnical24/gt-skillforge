# Repository patterns

Read when: designing a repository's contract, caching/read strategy, pagination, mapping DTO→entity, combining sources, or testing repositories.
Targets: Dart 3.14, Riverpod 3, Drift/dio (see the persistence and networking skills for engine details).

## Contract rules

- Interface in `domain/` (`abstract interface class`), implementation in `data/`; return domain entities, throw/return typed `Failure`.
- Reads that can change expose `Stream<T>` (from the DB); one-shot reads return `Future<T>`; commands return `Future<void>` or the created entity.
- Name by intent (`watchInbox`, `markRead`), not by transport (`getJson`).
- A repository owns one aggregate or closely related set; no repository depends on another repository (compose in controller/use case).
- No Flutter imports, no `BuildContext`.

## Read strategies

| Strategy | Behaviour | Use |
|---|---|---|
| Network only | fetch each time | rarely changing, must be fresh (payment status) |
| Cache-first (SWR) | emit local, refresh in background, emit again | feeds, lists, profile |
| Cache with TTL | refresh if older than N | reference data (countries, config) |
| Network-first with fallback | try network, fall back to cache on failure | search results, small data |
| Local only | DB truth, sync separate | offline-first entities |

```dart
@override
Stream<List<Note>> watchAll() async* {
  unawaited(_refreshIfStale());                           // fire and forget, errors → status stream
  yield* _dao.watchAll().map((r) => r.map((e) => e.toEntity()).toList());
}

Future<void> _refreshIfStale() async {
  if (!await _meta.isStale('notes', ttl: const Duration(minutes: 10))) return;
  try {
    final dtos = await _api.list();
    await _dao.replaceAll(dtos.map((d) => d.toRow()).toList());      // transaction
    await _meta.touch('notes');
  } on Failure catch (f) { _status.add(SyncStatus.failed(f)); }
}
```
Expose `SyncStatus` (idle/refreshing/failed(failure, lastSuccessAt)) separately so the UI shows stale banners without losing data.

## Pagination

```dart
class PagedResult<T> { const PagedResult(this.items, this.nextCursor); final List<T> items; final String? nextCursor; }
Future<PagedResult<Post>> page({String? cursor, int limit = 20});
```
Cursor over offset where order can change; dedupe by id when merging; end-of-list sentinel; keep page state in the controller, not repository; persist first page for fast cold start. For DB-backed infinite lists use keyset queries (`WHERE (updated_at, id) < (?, ?) ORDER BY ... LIMIT`).

## Mapping

| From → To | Where | Notes |
|---|---|---|
| JSON → DTO | `fromJson` in data | tolerant: unknown enums, missing optionals |
| DTO → entity | `toEntity()` extension in data | validate invariants; dates UTC; money minor units |
| entity → DTO | `toDto()` | only fields the API accepts |
| row ↔ entity | `toEntity()`/`toCompanion()` | |
Mappers are pure and unit-tested with fixtures (include malformed/null cases).

## Combining sources

```dart
Future<User> me() async {
  final cached = await _dao.me();
  try { final fresh = (await _api.me()).toEntity(); await _dao.saveMe(fresh); return fresh; }
  on NetworkFailure { if (cached != null) return cached; rethrow; }
}
```
Merge rule must be explicit: server wins unless local pending; document in the repository's doc comment.

## Commands and optimistic updates

Apply to local DB immediately, enqueue/send, reconcile on result; failure rolls back or marks failed (see persistence skill's outbox). Do not mutate entity lists in controllers: ask the repository.

## Cancellation and concurrency

Accept an optional `CancelToken`/`Future`-cancellation param only for expensive reads; guard concurrent refreshes with a shared in-flight `Future` (`_inflight ??= _refresh().whenComplete(() => _inflight = null)`); serialize writes per entity.

## Caching in memory

Small immutable lookups: `Map<String, ({DateTime at, T value})>` with TTL inside repository; never global statics; clear on logout (repository provider depends on session so it is recreated).

## Testing

| Test | How |
|---|---|
| Success mapping | fake API returning fixture JSON, assert entities |
| Failure mapping | fake throws each exception type → expected `Failure` |
| SWR | stale cache + API change → stream emits old then new |
| Offline | API throws network → cached data still emitted, status failed |
| Concurrency | two `refresh()` calls → one API call |
| Pagination | cursor chain, dedupe, end |
Use in-memory Drift and hand-written fake services (`implements NotesApi`).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| UI flickers empty then data | repository emits network result only | emit cache first |
| Data from previous user | singleton repository with cached state | session-scoped provider |
| Duplicate rows | upsert keyed on server id but offline temp id differs | client IDs from creation |
| Hidden failures | refresh errors swallowed | expose status stream |
| Repositories calling each other | convenience | controller/use-case orchestration |

## Checklist

- [ ] Interface in domain, no transport types leak
- [ ] Read strategy chosen and documented per repository
- [ ] Mappers pure and tested
- [ ] Refresh status observable; cache cleared on logout
- [ ] Tests for success, each failure, stale/offline paths
