# dio client setup

Read when: creating or auditing the HTTP client, interceptors, typed errors, cancellation, uploads/downloads, or client tests.
Targets: dio 5.x (verify with `flutter pub add dio`), Riverpod 3, Dart 3.14.

## Failure model

```dart
sealed class Failure implements Exception {
  const Failure(this.message);
  final String message;
}
final class NetworkFailure extends Failure { const NetworkFailure() : super('network'); }
final class TimeoutFailure extends Failure { const TimeoutFailure() : super('timeout'); }
final class UnauthorizedFailure extends Failure { const UnauthorizedFailure() : super('unauthorized'); }
final class ForbiddenFailure extends Failure { const ForbiddenFailure() : super('forbidden'); }
final class NotFoundFailure extends Failure { const NotFoundFailure() : super('not_found'); }
final class ConflictFailure extends Failure { const ConflictFailure() : super('conflict'); }
final class RateLimitedFailure extends Failure { const RateLimitedFailure(this.retryAfter) : super('rate_limited'); final Duration? retryAfter; }
final class ValidationFailure extends Failure { const ValidationFailure(this.fields, [String? m]) : super(m ?? 'validation'); final Map<String, List<String>> fields; }
final class ServerFailure extends Failure { const ServerFailure(this.status, [this.code]) : super('server'); final int status; final String? code; }
final class CancelledFailure extends Failure { const CancelledFailure() : super('cancelled'); }
final class ParseFailure extends Failure { const ParseFailure() : super('parse'); }
final class UnknownFailure extends Failure { const UnknownFailure(this.cause) : super('unknown'); final Object cause; }
```

## Client factory

```dart
Dio buildDio({required String baseUrl, required Future<String?> Function() accessToken, required Locale Function() locale}) {
  final dio = Dio(BaseOptions(
    baseUrl: baseUrl,
    connectTimeout: const Duration(seconds: 12),
    sendTimeout: const Duration(seconds: 30),
    receiveTimeout: const Duration(seconds: 30),
    headers: {'Accept': 'application/json'},
    contentType: Headers.jsonContentType,
    validateStatus: (s) => s != null && s >= 200 && s < 300,       // default: non-2xx throws DioException(badResponse)
  ));
  dio.interceptors.addAll([
    RequestMetaInterceptor(locale: locale),                          // Accept-Language, X-Request-Id, X-App-Version
    // AuthInterceptor, RetryInterceptor: see token-refresh-retry reference
    if (kDebugMode) RedactingLogInterceptor(),
  ]);
  return dio;
}

final dioProvider = Provider<Dio>((ref) {
  final dio = buildDio(baseUrl: ref.watch(appConfigProvider).apiBaseUrl, accessToken: ..., locale: ...);
  ref.onDispose(() => dio.close(force: true));
  return dio;
});
```
Base URL per flavor: Android emulator reaches host machine at `10.0.2.2`, iOS simulator at `localhost`; physical devices need LAN IP or tunnel; HTTP cleartext needs explicit Android `usesCleartextTraffic`/iOS ATS exception for dev flavors only.

## Interceptors

```dart
class RequestMetaInterceptor extends Interceptor {
  RequestMetaInterceptor({required this.locale});
  final Locale Function() locale;
  @override
  void onRequest(RequestOptions o, RequestInterceptorHandler h) {
    o.headers['Accept-Language'] = locale().toLanguageTag();
    o.headers['X-Request-Id'] = const Uuid().v4();
    o.headers['X-App-Version'] = appVersion;
    h.next(o);
  }
}

class RedactingLogInterceptor extends Interceptor {
  @override
  void onResponse(Response r, ResponseInterceptorHandler h) {
    log.fine('${r.requestOptions.method} ${r.requestOptions.uri.path} → ${r.statusCode}');
    h.next(r);
  }
  @override
  void onError(DioException e, ErrorInterceptorHandler h) {
    log.warning('${e.requestOptions.method} ${e.requestOptions.uri.path} → ${e.response?.statusCode ?? e.type.name}');
    h.next(e);
  }
}
```
Per-request flags through `options.extra` (`{'auth': false, 'retry': false}`), read in interceptors.

## DioException → Failure

```dart
Failure mapDio(DioException e) => switch (e.type) {
  DioExceptionType.connectionTimeout || DioExceptionType.sendTimeout || DioExceptionType.receiveTimeout => const TimeoutFailure(),
  DioExceptionType.connectionError => const NetworkFailure(),
  DioExceptionType.cancel => const CancelledFailure(),
  DioExceptionType.badCertificate => const UnknownFailure('bad_certificate'),
  DioExceptionType.badResponse => _fromResponse(e.response!),
  DioExceptionType.unknown => e.error is SocketException ? const NetworkFailure() : UnknownFailure(e),
};

Failure _fromResponse(Response r) {
  final body = r.data is Map<String, dynamic> ? r.data as Map<String, dynamic> : const <String, dynamic>{};
  return switch (r.statusCode) {
    401 => const UnauthorizedFailure(),
    403 => const ForbiddenFailure(),
    404 => const NotFoundFailure(),
    409 => const ConflictFailure(),
    422 => ValidationFailure(_fields(body), body['message'] as String?),
    429 => RateLimitedFailure(_retryAfter(r.headers.value('retry-after'))),
    final s? when s >= 500 => ServerFailure(s, body['code'] as String?),
    final s => ServerFailure(s ?? 0, body['code'] as String?),
  };
}
```
Wrap in a small helper used by every repository: `Future<T> guardCall<T>(Future<T> Function() f) async { try { return await f(); } on DioException catch (e) { throw mapDio(e); } on FormatException catch (_) { throw const ParseFailure(); } }`.

## Typed requests and parsing

```dart
class NotesApi {
  NotesApi(this._dio);
  final Dio _dio;
  Future<Page<NoteDto>> list({String? cursor, CancelToken? cancel}) => guardCall(() async {
        final r = await _dio.get<Map<String, dynamic>>('/v1/notes', queryParameters: {if (cursor != null) 'cursor': cursor}, cancelToken: cancel);
        return Page.fromJson(r.data!, NoteDto.fromJson);
      });
}
```
Large JSON: `dio.transformer = BackgroundTransformer()..jsonDecodeCallback = (s) => compute(jsonDecode, s);` (default `BackgroundTransformer` already decodes off-thread for large payloads).

## Cancellation

```dart
@riverpod
Future<List<Note>> notes(Ref ref) {
  final cancel = CancelToken();
  ref.onDispose(cancel.cancel);
  return ref.watch(notesApiProvider).list(cancel: cancel).then((p) => p.items.map((d) => d.toEntity()).toList());
}
```
`CancelledFailure` is not shown to the user.

## Uploads and downloads

```dart
final form = FormData.fromMap({'file': await MultipartFile.fromFile(path, filename: name, contentType: DioMediaType('image', 'jpeg')), 'note_id': id});
await dio.post('/v1/attachments', data: form, onSendProgress: (sent, total) => progress.value = sent / total, cancelToken: cancel);

await dio.download(url, savePath, onReceiveProgress: (r, t) {...}, deleteOnError: true);
```
Large: stream file (`Stream` body with `Headers.contentLengthHeader`), compress images before upload, resumable (tus/S3 multipart) via presigned URLs from backend. Background upload when app is suspended needs platform support (WorkManager/URLSession background) via plugin (verify). Validate content type/size client-side but trust server checks.

## http package (minimal)

`http.Client` in a provider with `.timeout()` on each call; inject for testing via `package:http/testing.dart` `MockClient`. No interceptors: write a small `send` wrapper for headers/auth.

## Testing

```dart
class FakeAdapter implements HttpClientAdapter { /* returns ResponseBody.fromString(json, 200, headers: {...}) per route */ }
final dio = Dio(BaseOptions(baseUrl: 'http://test'))..httpClientAdapter = FakeAdapter({'GET /v1/notes': (200, '{"items":[]}')});
```
Or `http_mock_adapter` (verify) / `mocktail` on `Dio`. Assert: headers set, error mapping table (each status), cancel, timeout (adapter delays), parse failures. Integration: run against local Laravel/Serverpod dev server in CI where feasible.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `DioException` leaks to UI | no mapping | guardCall in repositories |
| Requests hang | no timeouts | set all three |
| 422 body lost | `validateStatus` default OK but parsing `e.response?.data` as String | check `data is Map` |
| Android emulator can't reach localhost | uses emulator loopback | `10.0.2.2` |
| Cleartext blocked on release | HTTP URL | HTTPS only; dev-only exceptions |
| Memory growth | new Dio per call | single instance, `close` on dispose |
| Duplicate logs with tokens | verbose `LogInterceptor` | custom redacting logger |
| Wrong locale on server | header not updated | read locale lazily per request |

## Checklist

- [ ] Single client, timeouts, headers, base URL from config
- [ ] Failure sealed class and one mapping function with tests
- [ ] CancelToken on provider/screen lifecycle
- [ ] Redacted logging; no secrets in app
- [ ] Fake adapter tests for success, each error class, cancel
