---
name: flutter-networking
description: Use for Flutter HTTP clients: dio/http setup, interceptors, token refresh, retries, cancellation, error mapping, uploads, codegen clients, and Laravel REST or Serverpod client integration.
---

# Flutter Networking

Targets: dio 5.x (default), `http` for tiny needs, optional retrofit/OpenAPI codegen, Serverpod generated client. Versions: `flutter pub add` resolves current (verify). Pairs with the repository layer in the data skill.

## Quick rules

- One configured client per backend, created in a provider; features never construct `Dio()`/`http.Client()` themselves.
- Set `baseUrl` from build config (`--dart-define-from-file`), explicit timeouts (connect 10–15 s, send 30 s, receive 30 s), `Accept: application/json`, `User-Agent`/app-version headers, `Accept-Language` from current locale.
- Interceptor order: request-id/headers → auth → retry → logging (redacting) → error mapping. Keep each interceptor single-purpose.
- Single-flight token refresh: concurrent 401s wait for one refresh, then replay once; refresh uses a separate client without the auth interceptor; failure → sign out.
- Retry only idempotent calls (GET/HEAD/PUT/DELETE, or POST with an idempotency key) on network/timeouts/502/503/504/429; exponential backoff + jitter, max 3, honor `Retry-After`; never retry 4xx except 408/429.
- Map every failure once into a typed `Failure` (network, timeout, unauthorized, forbidden, notFound, validation(fields), conflict, rateLimited, server, cancelled, parse, unknown) at the repository boundary; UI never sees `DioException`.
- Pass `CancelToken` tied to provider disposal / screen lifecycle; ignore stale responses.
- Parse JSON off the main isolate when payloads are large (`compute`/`Isolate.run`, dio `BackgroundTransformer` default); tolerant parsing (unknown enum → fallback, optional fields).
- Log method, path, status, duration, request id; never bodies/headers containing tokens or PII; no logging interceptor in release unless redacted.
- No secrets in the app: only public API base URLs and public client ids. Certificate pinning only with an operational rotation plan (see security skill).
- Connectivity: check reachability by making the request; use `connectivity_plus` only as a hint to trigger sync/refresh.
- Uploads/downloads: stream from file, show progress (`onSendProgress`), resumable/chunked for large files, background transfers via platform APIs/plugins (verify).
- Test with a fake adapter or local server; assert headers, retries, refresh, error mapping.

## Decision table

| Need | Use |
|---|---|
| General REST app | dio + repository + DTOs (`json_serializable`/`freezed`) |
| Few simple GETs | `http` package |
| Large REST API with OpenAPI spec | OpenAPI generator (dart-dio) or retrofit-style codegen (verify maintained) |
| Serverpod backend | generated protocol client; wrap in repository |
| Laravel backend | dio + Sanctum/Passport token flow; API Resources shape (`data`, `links`, `meta`) |
| GraphQL | graphql_flutter/ferry (verify) behind same repository interface |
| Realtime | `web_socket_channel`, SSE via dio stream, or Serverpod streaming endpoints |

## References

| File | Read when |
|---|---|
| `references/dio-client.md` | building the client, interceptors, error mapping, cancellation, uploads/downloads, testing, flavors |
| `references/token-refresh-retry.md` | auth interceptor, single-flight refresh, retry/backoff, idempotency keys, rate limits, offline queue hooks |
| `references/backend-clients-and-codegen.md` | Laravel REST conventions, Serverpod client, OpenAPI/retrofit codegen, pagination, versioning, contract tests |
