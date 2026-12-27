# Laravel and Serverpod integration (client side)

Read when: the Flutter app talks to a Laravel REST API or a Serverpod server and you need contract, auth, error, pagination and environment patterns for the repository layer.
Targets: dio 5.x, Serverpod generated client (verify major version and auth modules in docs.serverpod.dev), Laravel Sanctum/Passport with API Resources (verify). Detailed interceptors and refresh code are in the networking skill.

## Choosing contract style

| Backend | Contract source | Client approach |
|---|---|---|
| Laravel REST | OpenAPI (Scribe/Scramble) or written API docs | hand-written API classes or OpenAPI-generated client; DTOs via json_serializable |
| Serverpod | endpoints + `.spy.yaml` models → generated protocol | use generated client directly inside repositories |
Rule: the repository interface is identical regardless of backend, so the UI and tests do not change if the backend does.

## Laravel client checklist

| Topic | Do |
|---|---|
| Headers | `Accept: application/json`, `Authorization: Bearer <token>`, `Accept-Language`, `X-App-Version` |
| Envelope | unwrap `{data}`; collections `{data, links, meta}` |
| Errors | 422 `errors{field:[…]}` → `ValidationFailure`; 401 → session check; 403 policy; 429 `Retry-After`; 5xx → retry GET |
| Auth | Sanctum token (no refresh) or Passport OAuth2 (refresh); mobile must not use cookie/CSRF SPA mode |
| Pagination | `?page=`/`?cursor=`, `per_page` capped by server; read `links.next` |
| Filtering | `filter[...]`, `sort`, `include` conventions; build query via typed objects |
| Uploads | multipart; PUT/PATCH as POST + `_method` |
| Time | ISO-8601; assume UTC; parse `.toUtc()` |
| Idempotency | send `Idempotency-Key` on POST create; server middleware dedupes |
| Versioning | `/api/v1`; send app version; server can return an "update required" signal |
Local dev: Laravel at `http://10.0.2.2:8000` (Android emulator), `http://localhost:8000` (iOS sim), LAN IP on devices; dev flavor allows cleartext only.

```dart
class LaravelPage<T> {
  LaravelPage(this.items, {this.nextPageUrl});
  final List<T> items; final String? nextPageUrl;
  factory LaravelPage.fromJson(Map<String, dynamic> j, T Function(Map<String, dynamic>) f) => LaravelPage(
        (j['data'] as List).map((e) => f(e as Map<String, dynamic>)).toList(),
        nextPageUrl: (j['links'] as Map?)?['next'] as String?);
}
```

## Serverpod client checklist

| Topic | Do |
|---|---|
| Creation | `Client(apiUrl)` once in a provider; close on dispose |
| Calls | `client.<endpoint>.<method>(...)`; typed args/returns; no manual JSON |
| Models | generated classes; map to domain entities when UI should not depend on protocol |
| Errors | catch `ServerpodClientException` (status code), your declared serializable exceptions, `SocketException`; map to `Failure` |
| Auth | Serverpod auth modules + Flutter session manager (verify package names for your version); behind `AuthRepository` |
| Streaming | endpoint returning `Stream`/streaming methods → `StreamNotifier`; handle reconnect and cancellation |
| Codegen | `serverpod generate` on server change; CI check client is up to date |
| Hosts | emulator `http://10.0.2.2:8080/`; production HTTPS; web needs CORS |
| Migrations | server-side concern; client must tolerate older/newer server during rollout (feature flags) |
Generated client lives in `<project>_client` package; share via path/workspace dependency.

## Environment config

```
--dart-define-from-file=config/dev.json     # {"API_URL":"http://10.0.2.2:8080/","SENTRY_DSN":""}
```
Read with `String.fromEnvironment('API_URL')` in one `AppConfig`; per-flavor files committed without secrets; production values injected by CI. Public identifiers only.

## Error parity table

| Situation | Laravel | Serverpod | Failure |
|---|---|---|---|
| Not logged in | 401 | 401 / unauthenticated exception | Unauthorized |
| Not allowed | 403 | forbidden/auth scope failure | Forbidden |
| Validation | 422 + errors | declared exception with fields | Validation |
| Missing | 404 | null return or exception (design choice) | NotFound |
| Conflict | 409 | declared exception | Conflict |
| Throttle | 429 | custom/rate limit | RateLimited |
| Unexpected | 500 | 500 | Server |
Prefer server-side stable error `code`s over messages.

## Realtime and push

Laravel: Reverb/Pusher-compatible websockets via `web_socket_channel` or a Pusher client package (verify), private channels need auth endpoint with the bearer token; Serverpod: streaming endpoints or server events. Push token registration endpoints on either backend; treat realtime as a hint to refetch.

## Contract tests and local dev

- Fixtures for each endpoint in `test/fixtures/api/`.
- Compose file/`make dev` to boot backend + db for integration tests; seed deterministic data.
- Nightly job pulls the staging OpenAPI and diffs; for Serverpod, regenerated client must have empty `git diff`.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| HTML login page returned | no `Accept: application/json` | header |
| Device can't reach local server | `localhost`/firewall | LAN IP, same network, port open |
| Serverpod model mismatch crash | stale generated client | regenerate, CI diff |
| Wrong pagination counts | page numbers with inserts | cursor |
| Sign-out loops | refresh endpoint intercepted by auth interceptor | separate client |
| Time off by hours | local parse | UTC parse and display conversion |

## Checklist

- [ ] Repository interface backend-agnostic
- [ ] Error table implemented and unit-tested for the chosen backend
- [ ] Config via dart-define files; no secrets
- [ ] Contract drift detected in CI
- [ ] Dev host addresses documented for emulator, simulator, device
