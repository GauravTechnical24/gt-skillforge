# Persistence, Offline-First and Synchronization

Read when: choosing storage, designing outbox, conflict and sync policy.

## 1. Pick storage by data shape and sensitivity

| Need | Suitable approach | Examples |
|---|---|---|
| Small non-sensitive preferences | Key-value store | Theme, locale, onboarding flag |
| Credentials/secrets | Platform-backed secure storage | Refresh token, encryption key |
| Structured searchable records | SQL/local database | Customers, orders, tasks |
| Large files/media | File/object storage | Images, documents, downloads |
| Server-owned canonical data | Backend API/database | Account, subscription entitlement, payment status |

Do not store passwords or secrets in ordinary preferences. Secure storage is not a substitute for backend authorization or a complete threat model.

## 2. Key-value preferences

Use for small settings, not relational records.

```dart
abstract interface class PreferencesService {
  Future<bool?> readDarkMode();
  Future<void> writeDarkMode(bool enabled);
}

class SettingsRepository {
  SettingsRepository(this._preferences);
  final PreferencesService _preferences;

  Future<bool> loadDarkMode() async =>
      await _preferences.readDarkMode() ?? false;

  Future<void> saveDarkMode(bool enabled) =>
      _preferences.writeDarkMode(enabled);
}
```

The ViewModel owns the current screen state; repository/service owns persistence. Decide how to handle write failure (show error, restore previous value, or keep an explicit unsaved state).

## 3. SQL persistence

Use SQL when data has relationships, filtering, sorting, transactions, or meaningful query requirements.

Recommended safeguards:
- Parameterized queries; never concatenate untrusted user input into SQL.
- Schema versioning and migrations.
- Transactions for multi-step updates.
- Appropriate indexes and constraints.
- Foreign keys where relationships require them.
- Explicit deletion and retention policy.
- Database access isolated behind a service/repository.
- Test migrations and upgrade paths using representative old schemas.

Illustrative pseudocode (adapt to the chosen SQLite/Drift/database API):

```dart
Future<int> insertCustomer(CustomerRow row) {
  return database.insert(
    'customers',
    row.toMap(),
    conflictAlgorithm: ConflictAlgorithm.abort,
  );
}

Future<List<Map<String, Object?>>> searchCustomers(String query) {
  return database.query(
    'customers',
    where: 'name LIKE ?',
    whereArgs: ['%$query%'],
  );
}
```

The exact database package APIs must be checked against the installed package version.

## 4. Offline-first means local and remote data are coordinated

The repository decides:
- Whether reads come from local, remote, or both.
- When local cache is refreshed.
- How writes are recorded.
- What is pending synchronization.
- How conflicts and retries are resolved.

### Read strategies

**Remote-first with local fallback**
1. Request server data.
2. On success, persist local cache and return.
3. On failure, return cached data if available.
4. If no cache exists, return a meaningful error.

**Local-first stream**
1. Emit local cached data immediately.
2. Fetch server data.
3. Save fresh data locally.
4. Emit updated local data.
5. UI observes one consistent stream.

**Local-only read with background refresh**
- UI reads local database.
- A sync process refreshes it.
- Suitable when stale data is acceptable and clearly communicated.

### Write strategies

**Online-only**
- Send server request.
- Persist confirmed result locally.
- Use when server validation/authorization must happen before accepting the operation.

**Offline-first write**
- Save locally with `pending` sync status.
- Add a durable outbox operation.
- UI can show the local change immediately.
- Sync worker sends operation when possible.
- Mark confirmed only after server acknowledgement.

## 5. Durable outbox design

Do not rely only on an in-memory list or a boolean flag. A durable operation record can contain:

```text
id (client-generated UUID)
entity_type
entity_id
operation_type
payload
created_at
attempt_count
next_attempt_at
status (pending / in_progress / failed / completed)
idempotency_key
last_error_code
```

Use idempotency keys for retried create/payment-like operations where the server supports them. Server APIs should safely deduplicate repeated requests.

## 6. Retry and conflict handling

- Retry transient network/server failures with bounded exponential backoff and jitter.
- Do not endlessly retry validation, authorization, or permanent business-rule failures.
- Respect server retry hints such as `Retry-After` when applicable.
- Handle expired authentication by refreshing/re-authenticating safely.
- Define a conflict policy: server wins, client wins, field-level merge, version check, or user resolution.
- Use server timestamps/version numbers when possible; device clocks can be wrong.
- Handle delete tombstones so deleted records are not accidentally resurrected.
- Ensure sync can resume after app termination.
- Make each sync operation idempotent.

Connectivity indicators do not prove that the backend is reachable. Attempt the real request and handle failure.

## 7. Background synchronization

The OS controls background execution. Do not promise exact execution times. Use a suitable maintained background-work solution only when needed. Also trigger reconciliation on app foreground, connectivity restoration, manual refresh, or important user workflows.

Push notifications can signal that remote data changed; treat them as a hint to fetch/reconcile canonical data, not as the canonical record itself.

## 8. Financial and entitlement safety

For payments, invoices, subscriptions, credits, or other high-impact operations:
- Local record creation does not equal payment confirmation.
- Use explicit states such as `draft`, `pending_verification`, `confirmed`, `failed`, `reversed`.
- Verify payment/store transactions on a trusted backend.
- Never grant paid entitlement solely from a client-side flag.
- Use idempotency and server reconciliation.
- Preserve an audit trail.
- Display pending status honestly while offline.

## 9. Optimistic UI

Optimistic UI shows the expected result immediately, then reconciles with the server.

Safe workflow:
1. Capture the previous state.
2. Apply a temporary optimistic state.
3. Mark the operation pending if useful.
4. Send the request.
5. On success, replace with canonical server result.
6. On failure, restore the captured state or apply a conflict-aware reconciliation.
7. Prevent duplicate actions and stale responses.

Do not blindly revert to a hard-coded value. Multiple overlapping operations require operation IDs/versioning or serialization.
