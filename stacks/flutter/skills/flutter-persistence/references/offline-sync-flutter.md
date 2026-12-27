# Offline-first sync in Flutter (Drift + Riverpod + dio)

Read when: implementing an outbox, pull sync, conflict handling or sync status UI. Complements the data-layer guidance on schema and policy; this file is the working implementation.
Targets: drift 2.x, dio 5.x, Riverpod 3, Dart 3.14. Background execution plugins (workmanager etc.) are verify items.

## Architecture

```
UI ← Stream (Drift watch) ← Repository → Drift tables (source of truth)
                                   ↘ Outbox table → SyncWorker → API (dio)
                          Pull: SyncWorker → API → upsert into tables
```
UI never waits for the network for local writes. Server confirmation updates `syncState`.

## Tables

```dart
class Outbox extends Table {
  IntColumn get seq => integer().autoIncrement()();               // ordering
  TextColumn get entity => text()();                              // 'note'
  TextColumn get entityId => text()();
  TextColumn get op => text()();                                  // create | update | delete
  TextColumn get payload => text()();                             // JSON
  TextColumn get idempotencyKey => text()();                      // stable across retries
  IntColumn get attempts => integer().withDefault(const Constant(0))();
  DateTimeColumn get nextAttemptAt => dateTime().nullable()();
  TextColumn get lastError => text().nullable()();
  TextColumn get state => text().withDefault(const Constant('pending'))();   // pending | inflight | dead
}
class SyncMeta extends Table { TextColumn get key => text()(); TextColumn get value => text()(); @override Set<Column> get primaryKey => {key}; }   // 'notes_cursor'
```
Coalesce: when enqueuing an `update` for an entity that already has a pending `create`/`update`, merge payloads instead of adding rows; `delete` of a never-synced entity just removes both.

## Write path

```dart
Future<void> save(NoteEntity n) => db.transaction(() async {
      await notesDao.upsertAll([n.toCompanion(syncState: 'pending')]);
      await outboxDao.enqueue(entity: 'note', id: n.id, op: n.isNew ? 'create' : 'update', payload: n.toJson());
      // transaction ensures data + intent are atomic
    }).then((_) => ref.read(syncTriggerProvider).poke());
```
Client generates IDs (UUIDv4/ULID) so creates work offline and idempotently.

## Sync worker

```dart
class SyncWorker {
  SyncWorker(this._db, this._api, this._connected);
  bool _running = false;

  Future<void> run() async {
    if (_running) return; _running = true;
    try {
      await _push();
      await _pull();
    } finally { _running = false; }
  }

  Future<void> _push() async {
    while (true) {
      final item = await _db.outboxDao.nextDue(now: DateTime.now().toUtc());      // state=pending, nextAttemptAt<=now, order by seq
      if (item == null) return;
      await _db.outboxDao.markInflight(item.seq);
      try {
        final res = await _send(item);                                                  // idempotencyKey header
        await _db.transaction(() async {
          await _db.notesDao.applyServerResult(item.entityId, res);                     // serverVersion, syncState=synced
          await _db.outboxDao.remove(item.seq);
        });
      } on Failure catch (f) {
        switch (f) {
          case NetworkFailure() || TimeoutFailure() || ServerFailure(status: >= 500) || RateLimitedFailure():
            await _db.outboxDao.backoff(item.seq, attempts: item.attempts + 1);        // 2^n with jitter, cap 15 min
            return;                                                                     // stop pushing; try later (preserve order)
          case ConflictFailure():
            await _resolveConflict(item);
          case ValidationFailure() || ForbiddenFailure() || NotFoundFailure():
            await _db.outboxDao.markDead(item.seq, f.message);                         // surface to user, do not block queue
            await _db.notesDao.setSyncState(item.entityId, 'failed');
          case UnauthorizedFailure():
            return;                                                                     // auth layer handles refresh/sign-out
          default:
            await _db.outboxDao.backoff(item.seq, attempts: item.attempts + 1);
        }
      }
    }
  }

  Future<void> _pull() async {
    var cursor = await _db.syncMetaDao.get('notes_cursor');
    while (true) {
      final page = await _api.changes(since: cursor);                                   // server returns upserts + tombstones + next cursor
      await _db.transaction(() async {
        for (final c in page.changes) {
          final local = await _db.notesDao.byId(c.id);
          if (local?.syncState == 'pending') continue;                                  // local unsynced edit wins until pushed (or merge)
          c.deleted ? await _db.notesDao.hardDelete(c.id) : await _db.notesDao.upsertAll([c.toCompanion()]);
        }
        await _db.syncMetaDao.set('notes_cursor', page.nextCursor);
      });
      if (!page.hasMore) return;
      cursor = page.nextCursor;
    }
  }
}
```
Run triggers: app start, resume, connectivity regained, after a local write (debounced 1 s), periodic timer while foreground, push message (silent push tells to pull), platform background task (WorkManager/BGTaskScheduler via a plugin, best effort: verify). Guard with a mutex (`_running`) and cancellation on logout.

## Conflict policy

| Data | Policy |
|---|---|
| Free text/notes | last-writer-wins by `updatedAt` + server version check; on 409 keep both (duplicate with "conflict copy") or prompt |
| Counters/toggles | server merges operations (send deltas, not totals) |
| Financial/ledger | no overwrite: append-only entries, reversals; server confirms |
| Deletes | tombstones; delete wins unless edited after (policy decision) |
Send `If-Match: <serverVersion>`/`version` with updates; server returns 409 with latest copy → store in `conflict` table, UI shows resolution screen.

## Status in UI

```dart
final pending = ref.watch(pendingCountProvider);       // select count(*) from outbox where state != dead (stream)
final failed = ref.watch(failedItemsProvider);
```
- Per-item badge from `syncState` (pending clock, failed warning with retry/discard).
- Global banner: "Offline — changes will sync" (connectivity hint) and "Last synced 5 min ago" from `SyncMeta`.
- Retry action resets `state=pending`, `attempts=0`. Dead items remain visible until user acts.

## Reads: stale-while-revalidate

Repository returns `watch()` immediately from DB and triggers `refresh()` in background; `refresh` errors do not clear local data; show stale indicator based on `lastSyncedAt` older than TTL.

## Testing

| Test | How |
|---|---|
| Offline create persists | fake API throws `NetworkFailure`; assert row `pending` + outbox row; restart DB (new instance on same file) still has them |
| Replay after reconnect | switch fake to success; `run()`; outbox empty, row `synced` |
| Idempotency | API fake counts calls by key; crash after send before remove → resend same key, server dedupes |
| Ordering | create then update processed in seq order; failure stops queue |
| Conflict | fake returns 409; conflict row created; user choice applies |
| Pull skips pending | local pending edit not overwritten |
| Logout | worker cancelled; tables purged |
Use `fakeAsync` for backoff schedule; in-memory Drift.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Duplicate items on server | retry without idempotency key / new key per attempt | persist key in outbox row |
| Queue stuck forever | one poison item blocks | mark dead after N attempts or on 4xx and continue |
| Lost edits after pull | pull overwrote pending rows | skip/merge pending |
| Battery drain | tight retry loop / polling | backoff, trigger-based sync |
| Sync runs twice concurrently | multiple triggers | mutex/single worker provider |
| Deleted items reappear | no tombstones in pull | server sends deletions; keep `deletedAt` |
| Clock skew conflicts | device time used for ordering | use server version/ETag |

## Checklist

- [ ] Writes atomic with outbox rows; client-generated IDs
- [ ] Idempotency keys persisted; backoff with jitter; dead-letter handling
- [ ] Pull with cursor + tombstones; pending rows protected
- [ ] Visible sync status and retry/discard UI
- [ ] Tests cover offline restart, replay, conflict, logout
