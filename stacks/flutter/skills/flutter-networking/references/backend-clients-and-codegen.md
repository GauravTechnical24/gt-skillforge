# Backend clients: Laravel REST, Serverpod, codegen

Read when: integrating a Flutter app with a Laravel REST API or a Serverpod backend, generating API clients/DTOs, or designing pagination, versioning and contract tests.
Targets: dio 5.x, json_serializable/freezed, Serverpod (verify current major with `serverpod --version` and docs.serverpod.dev), Laravel 12/13-era Sanctum/Passport (verify). Backend internals are out of scope; this covers the client contract.

## Laravel REST conventions to rely on

| Topic | Convention | Client handling |
|---|---|---|
| Headers | always send `Accept: application/json` or Laravel may return HTML redirects/errors | set in `BaseOptions` |
| Auth | Sanctum personal access token (`Authorization: Bearer`), or Passport OAuth2 (refresh tokens) | token store; Sanctum has no built-in refresh: re-login on 401 unless backend adds rotation |
| Validation | HTTP 422 `{"message": "...", "errors": {"email": ["..."]}}` | map to `ValidationFailure.fields` |
| Resources | `{"data": {...}}` single; collections `{"data": [...], "links": {...}, "meta": {...}}` | unwrap `data` in API layer |
| Pagination | `paginate()`: `meta.current_page/last_page/total`, `links.next`; `cursorPaginate()`: `next_cursor`/`links.next` | prefer cursor for feeds; page-number for admin lists |
| Errors | 401 unauthenticated, 403 policy, 404, 419 only for cookie/CSRF SPA flow (not for mobile tokens), 429 throttle with `Retry-After` | map as in dio-client |
| Dates | ISO-8601 (UTC if configured) | parse `DateTime.parse(...).toUtc()` |
| IDs | integer or ULID/UUID | model as `String` unless sure |
| Filters | `?filter[status]=open&sort=-created_at&include=author` (Spatie QueryBuilder style) | build via typed query objects |
| Uploads | `multipart/form-data`; for PUT/PATCH use POST + `_method=PUT` | FormData |
| Push token | endpoint to register/unregister device token | see push skill |
Ask the backend for an OpenAPI/Scribe/Scramble spec so the client can be generated and diffed in CI.

## Serverpod client

Serverpod generates a typed client from endpoints and models; the app calls methods, not URLs.
```
# server project: define model in lib/src/models/note.spy.yaml (verify extension for your version), endpoint class in lib/src/endpoints/
serverpod generate            # regenerates server code and <project>_client
```
```dart
final client = Client(
  const String.fromEnvironment('API_URL', defaultValue: 'http://localhost:8080/'),     // Android emulator: http://10.0.2.2:8080/
  // authenticationKeyManager / session manager from the auth module (verify per Serverpod version)
)..connectivityMonitor = FlutterConnectivityMonitor();     // from serverpod_flutter

final clientProvider = Provider<Client>((ref) { final c = Client(ref.watch(appConfigProvider).apiUrl); ref.onDispose(c.close); return c; });

class NotesRepositoryServerpod implements NotesRepository {
  NotesRepositoryServerpod(this._c);
  final Client _c;
  @override
  Future<List<Note>> list() async {
    try { return await _c.notes.list(limit: 50); }               // generated models used as DTOs
    on ServerpodClientException catch (e) { throw mapServerpod(e); }
    on SocketException { throw const NetworkFailure(); }
  }
}
```
- Wrap generated client in repositories; map generated models to domain entities if the UI should not depend on protocol classes (common: use them directly in small apps, map in large ones).
- Custom exceptions declared in the model files are generated on both sides: `catch (e) { if (e is NoteConflictException) ... }`.
- Streaming endpoints return `Stream<T>`; expose as `StreamNotifier`/Riverpod `Stream` and handle reconnect.
- Auth: use Serverpod's auth modules and the Flutter session manager from them; verify current package names (the auth modules were reorganized in recent major versions). Keep the same repository interface so the app code does not care.
- Regenerate client on every server model change, commit client package (monorepo) or publish privately; CI step `serverpod generate && git diff --exit-code`.
- Run server locally: Docker for Postgres/Redis, `dart bin/main.dart --apply-migrations` (verify flags).
- Web/Flutter web needs CORS config on the server.

## DTO codegen

```dart
@freezed
abstract class NoteDto with _$NoteDto {
  const factory NoteDto({
    required String id, required String title,
    @JsonKey(name: 'created_at') required DateTime createdAt,
    @Default(NoteStatus.open) @JsonKey(unknownEnumValue: NoteStatus.unknown) NoteStatus status,
  }) = _NoteDto;
  factory NoteDto.fromJson(Map<String, dynamic> j) => _$NoteDtoFromJson(j);
}
```
Config `build.yaml`: `json_serializable: options: field_rename: snake` to avoid per-field `@JsonKey` for snake_case APIs. Map DTO → entity in `extension NoteDtoX on NoteDto { Note toEntity() => ... }`. Freezed 3.x uses `abstract class` / `sealed class` modifiers (verify with installed version).

## OpenAPI and retrofit-style generation

| Option | Notes |
|---|---|
| openapi-generator `dart-dio` | full client from spec; heavy; pin generator version; commit output under `packages/api_client` (verify current maturity) |
| `retrofit` + `retrofit_generator` | annotate abstract class (`@GET('/notes')`); good for hand-written contracts; verify maintenance |
| Hand-written API classes (as in dio-client) | simplest, easiest to review; recommended below ~30 endpoints |
Rules: generated code in a separate package/folder excluded from lints and coverage; never edit by hand; regenerate in CI and fail on diff; wrap generated clients with the same repository/failure mapping.

## Pagination in the client

```dart
class Page<T> { const Page({required this.items, this.nextCursor}); final List<T> items; final String? nextCursor; bool get hasMore => nextCursor != null; }
```
Laravel `paginate`: derive `nextCursor` from `links.next` (opaque URL: pass as-is via `dio.getUri`, or parse page number). Always dedupe by id when merging pages (inserts shift offsets).

## Versioning and compatibility

- Prefix routes `/api/v1`; send `X-App-Version`/build number; backend can return 426 or a `min_supported_version` from a config endpoint → app shows "update required" screen (store link).
- Tolerate additive changes (ignore unknown fields); treat removed/renamed fields via flags/version checks, not crashes.
- Feature discovery via `/v1/config` (flags, limits, maintenance mode) fetched at start with cache.

## Contract tests

- Record sample responses (including errors/422/429) under `test/fixtures/api/`; parse tests for every DTO; a CI job that fetches the staging OpenAPI and diffs against the committed snapshot.
- For Serverpod, generated client guarantees compile-time contract; add integration tests against a local server for auth and streaming.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| HTML in response / redirect to /login | missing `Accept: application/json` | header on every request |
| Laravel 419 | using cookie-based SPA auth in a mobile app | switch to token auth |
| Serverpod client can't connect on device | `localhost` | LAN IP/tunnel, correct port, HTTPS in prod |
| Generated client stale | server models changed | regenerate + CI diff |
| Enum crash on new server value | strict parsing | `unknownEnumValue` fallback |
| Duplicates in infinite list | offset pagination under inserts | cursor pagination + dedupe |
| Dates shifted | parsed as local | `.toUtc()` and store/display separately |

## Checklist

- [ ] Contract source of truth identified (OpenAPI / Serverpod protocol) and checked in CI
- [ ] Failure mapping covers 401/403/404/409/422/429/5xx for the chosen backend
- [ ] DTOs tolerant; entities separate from DTOs
- [ ] Update-required and maintenance flows exist
- [ ] Generated code isolated and reproducible
