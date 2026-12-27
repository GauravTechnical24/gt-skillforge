---
name: flutter-persistence
description: Use for Flutter local storage: Drift (SQLite) schemas and migrations, shared_preferences, secure storage, caching, file storage, offline-first sync with an outbox, and storage tests.
---

# Flutter Local Persistence and Offline Sync

Targets: Drift 2.x + `drift_flutter`, `shared_preferences` (async APIs), `flutter_secure_storage`, Riverpod 3. Verify versions with `flutter pub add`. Offline theory (outbox schema, conflict policy) is in the data skill; this skill is the Flutter implementation.

## Quick rules

- Pick storage by data shape: settings → preferences; secrets/tokens → secure storage; queryable/relational/offline data → Drift (SQLite); blobs/exports → app-private files; HTTP cache → `dio` cache interceptor or repository tables.
- Database access only inside DAOs/repositories; widgets and notifiers never see `AppDatabase`. Expose `Stream`s (`.watch()`) so UI reacts to writes.
- Local DB is the source of truth for offline features; repository reads local, refreshes from network, writes local first then enqueues sync.
- Every schema change bumps `schemaVersion` with a tested migration; use `make-migrations`/schema export and migration tests; never edit shipped migrations.
- Keep one `AppDatabase` instance (provider, `keepAlive`), closed on dispose; opened lazily off the UI isolate (`driftDatabase` default, optionally background isolate).
- Wrap multi-step writes in `transaction`; add indexes for filtered/sorted columns; use batches for bulk inserts.
- Store timestamps UTC (`dateTime()` as unix seconds or ISO), money as integer minor units, enums as text with a converter and unknown fallback.
- Preferences: use the async API (`SharedPreferencesAsync` or `SharedPreferencesWithCache`) behind a typed `SettingsRepository`; no raw keys scattered; no sensitive data.
- Secure storage: tokens and encryption keys only; small values; wrap behind an interface; handle read failures (corrupted keystore) by clearing session, not crashing.
- Logout/account switch: delete user-scoped rows/files/prefs, secure storage entries and in-memory providers; DB per user or `userId` column on every table with a tested purge.
- Backup: exclude tokens/DB from Android auto-backup (`android:allowBackup`/`dataExtractionRules`) and iOS `isExcludedFromBackup` when data is sensitive or device-bound.
- Encrypt at rest (SQLCipher variant) only when threat model needs it and a key-management plan exists (verify packages).
- Test with in-memory DB (`NativeDatabase.memory()`), fake clocks, and migration tests from every released version.

## Decision table

| Data | Choice | Notes |
|---|---|---|
| Theme, locale, onboarding flags | `SharedPreferencesAsync` | typed wrapper |
| Access/refresh tokens, DB key | secure storage | Keystore/Keychain |
| Lists, entities, search, sync state | Drift | relations, FTS5, streams |
| Simple key→JSON cache with TTL | Drift table `cache_entries` or `hive_ce`/`isar`-style stores (verify maintenance) | prefer Drift to avoid second engine |
| Images/files | `path_provider` app support dir + cache manager | store paths in DB |
| Large structured blobs | files + metadata row | not in prefs |
| Cross-isolate/background tasks | Drift with isolate connection (`DriftIsolate`) / shared DB file | WorkManager tasks open their own connection |

## References

| File | Read when |
|---|---|
| `references/drift-database.md` | defining tables, DAOs, queries, streams, migrations, indexes, FTS, testing, isolates |
| `references/preferences-and-secure-storage.md` | typed settings, async prefs API, secure storage options, files, cache policy, logout cleanup, backup rules |
| `references/offline-sync-flutter.md` | implementing outbox, sync worker, conflict handling, pull sync, status UI, tests (Drift + Riverpod + dio) |
