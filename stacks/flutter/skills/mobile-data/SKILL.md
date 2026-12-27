---
name: mobile-data
description: Use for REST/GraphQL clients, auth tokens, serialization, local storage, offline-first sync, outbox, caching, retries and typed failures.
---

# Data Layer: API, Storage, Offline

## Layers

```
Service (one external system, DTOs) → Repository (mapping, cache, retry, sync, source of truth) → State holder → UI
```
Widgets never touch HTTP or the database. Keep DTO, entity and UI state separate; map explicitly at boundaries.

## API

1. Read the real contract (OpenAPI, schema, backend code). Do not guess fields or change contracts in a client task.
2. One configured HTTP client via DI: timeouts (connect 10-15 s, receive 30 s), cancellation, redacted logging, auth interceptor.
3. Map low-level errors once, in the repository, to a closed type: `NetworkUnavailable, Timeout, Unauthorized, Forbidden, NotFound, Validation, Server, Unknown`.
4. Retry only idempotent calls (GET/PUT/DELETE), exponential backoff with jitter, max 3, honor `Retry-After`. Never blindly retry validation/auth failures or POSTs without an idempotency key.
5. Tolerant parsing: unknown enum → `unknown`, optional fields default safely. UTC ISO-8601 dates. Money as integer minor units, never float.

## Auth

Short-lived access token, refresh token in secure storage, single-flight refresh (concurrent 401s wait for one refresh, retry once), clear session on refresh failure. Never trust decoded client claims as authorization. No private API keys in the app.

## Storage choice

| Data | Use |
|---|---|
| Small non-sensitive settings | key-value preferences |
| Tokens, secrets | Keystore/Keychain-backed secure storage |
| Relational or queryable data | SQL (Drift/Room/SwiftData) with migrations, parameterized queries |
| Documents, exports | files in app-private directory |

Plan logout and account-switch cleanup. Encrypt only with a key-management plan. Local save is never server confirmation.

## Offline-first (when a feature must work offline)

- Local DB is the source of truth; every write is local first and queued in a durable outbox.
- Reads: stale-while-revalidate, expose pending/stale status to the user.
- Sync is idempotent, retryable, cancellation-safe, conflict-aware. Deletes are tombstones. Never silently drop or merge financial records; use explicit reversals and audit trails.
- Connectivity state is not proof of reachability. Background tasks are best effort. Push is a signal to reconcile, not data.
- Payments and entitlements: states `draft → pending_verification → confirmed | failed | reversed`; only the trusted backend confirms.

Engine-level code lives in flutter-networking (dio, refresh, retry) and flutter-persistence (Drift, preferences, outbox implementation).

## Tests

Success, malformed payload, timeout, 401 refresh, 5xx, retry limits, restart with pending outbox, duplicate delivery, conflict, data isolation between accounts, migration up.

## References

| File | Read when |
|---|---|
| `references/persistence-offline.md` | storage choice, outbox schema, conflict handling, read/write strategies |
| `references/api-checklist.md` | wiring a new API endpoint |
| `references/repository-patterns.md` | repository contracts, SWR/TTL reads, pagination, mapping, tests |
| `references/serialization-and-models.md` | DTO/entity modelling, freezed/json_serializable, unions, dates, money |
| `references/laravel-serverpod-integration.md` | Laravel REST or Serverpod client contract, errors, pagination, environments |
