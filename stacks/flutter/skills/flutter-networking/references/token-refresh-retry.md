# Token refresh, retry and rate limits

Read when: implementing the auth interceptor, single-flight refresh, retry/backoff, idempotency keys, or handling 429/Retry-After.
Targets: dio 5.x, Dart 3.14. Token storage and session lifecycle live in the auth skill; this file covers the HTTP mechanics.

## Auth interceptor with single-flight refresh

```dart
class AuthInterceptor extends Interceptor {
  AuthInterceptor({required this.dio, required this.tokens, required this.refreshClient, required this.onSessionExpired});
  final Dio dio;                       // main client (to replay)
  final TokenStore tokens;             // read/write access + refresh tokens (secure storage behind)
  final Dio refreshClient;             // separate Dio: no AuthInterceptor, same baseUrl
  final void Function() onSessionExpired;
  Completer<String?>? _refreshing;     // single flight

  @override
  Future<void> onRequest(RequestOptions o, RequestInterceptorHandler h) async {
    if (o.extra['auth'] == false) return h.next(o);
    final t = await tokens.access();
    if (t != null) o.headers['Authorization'] = 'Bearer $t';
    h.next(o);
  }

  @override
  Future<void> onError(DioException e, ErrorInterceptorHandler h) async {
    final req = e.requestOptions;
    final isAuthCall = req.extra['auth'] == false;
    if (e.response?.statusCode != 401 || isAuthCall || req.extra['retried'] == true) return h.next(e);

    final failedToken = (req.headers['Authorization'] as String?)?.replaceFirst('Bearer ', '');
    final fresh = await _refresh(failedToken);
    if (fresh == null) { onSessionExpired(); return h.next(e); }

    try {
      req.headers['Authorization'] = 'Bearer $fresh';
      req.extra['retried'] = true;
      final res = await dio.fetch<dynamic>(req);               // replay once; body streams are not replayable: avoid for uploads
      h.resolve(res);
    } on DioException catch (e2) {
      h.next(e2);
    }
  }

  Future<String?> _refresh(String? failedToken) {
    if (_refreshing != null) return _refreshing!.future;       // waiters share the result
    final c = _refreshing = Completer<String?>();
    () async {
      try {
        final current = await tokens.access();
        if (current != null && current != failedToken) { c.complete(current); return; }   // another request already refreshed
        final rt = await tokens.refresh();
        if (rt == null) { c.complete(null); return; }
        final r = await refreshClient.post<Map<String, dynamic>>('/v1/auth/refresh', data: {'refresh_token': rt}, options: Options(extra: {'auth': false}));
        await tokens.save(access: r.data!['access_token'] as String, refresh: r.data!['refresh_token'] as String?);   // rotating refresh tokens
        c.complete(r.data!['access_token'] as String);
      } on DioException catch (e) {
        final permanent = e.response?.statusCode == 400 || e.response?.statusCode == 401 || e.response?.statusCode == 403;
        if (permanent) await tokens.clear();
        c.complete(null);                                      // transient errors: keep tokens, surface original failure
      } catch (_) {
        c.complete(null);
      } finally {
        _refreshing = null;
      }
    }();
    return c.future;
  }
}
```
Notes:
- Distinguish permanent refresh rejection (clear session) from transient network failure (keep session; user stays signed in offline).
- Proactive refresh: if the JWT `exp` is within 60 s, refresh before sending (decode only for expiry scheduling, never for authorization).
- Rotating refresh tokens: persist the new one atomically before releasing waiters; a crash between refresh and save can lock the user out, so write first.
- If the backend has no refresh tokens (e.g. Laravel Sanctum personal access tokens), skip this flow: on 401 sign out and ask to log in; or use short-lived token plus re-auth. Passport/OIDC provide refresh tokens.
- Multipart/stream bodies cannot be replayed; build requests via a factory closure or refresh before upload.

## Retry interceptor

```dart
class RetryInterceptor extends Interceptor {
  RetryInterceptor(this.dio, {this.maxRetries = 3, Random? rng}) : _rng = rng ?? Random();
  final Dio dio; final int maxRetries; final Random _rng;

  bool _retryable(DioException e) {
    final o = e.requestOptions;
    if (o.extra['retry'] == false) return false;
    final idempotent = {'GET', 'HEAD', 'PUT', 'DELETE', 'OPTIONS'}.contains(o.method) || o.headers.containsKey('Idempotency-Key');
    if (!idempotent) return false;
    return switch (e.type) {
      DioExceptionType.connectionTimeout || DioExceptionType.sendTimeout || DioExceptionType.receiveTimeout || DioExceptionType.connectionError => true,
      DioExceptionType.badResponse => const {408, 429, 502, 503, 504}.contains(e.response?.statusCode),
      _ => false,
    };
  }

  @override
  Future<void> onError(DioException e, ErrorInterceptorHandler h) async {
    final attempt = (e.requestOptions.extra['attempt'] as int?) ?? 0;
    if (attempt >= maxRetries || !_retryable(e)) return h.next(e);
    final retryAfter = int.tryParse(e.response?.headers.value('retry-after') ?? '');
    final backoff = retryAfter != null ? Duration(seconds: retryAfter) : Duration(milliseconds: (300 * pow(2, attempt)).toInt() + _rng.nextInt(250));   // jitter
    await Future<void>.delayed(backoff);
    if (e.requestOptions.cancelToken?.isCancelled ?? false) return h.next(e);
    e.requestOptions.extra['attempt'] = attempt + 1;
    try { h.resolve(await dio.fetch<dynamic>(e.requestOptions)); } on DioException catch (e2) { h.next(e2); }
  }
}
```
`Retry-After` can be an HTTP date; parse both (`HttpDate.parse`). Cap waits (e.g. 30 s) and give up with `RateLimitedFailure` so UI can show a message.

## Idempotency keys

Generate a UUID per user intent (not per attempt) and send `Idempotency-Key: <uuid>` on POSTs that create/charge; persist the key with the outbox entry so replays after restart reuse it. The backend must dedupe (Laravel: middleware storing key→response; Serverpod: unique constraint on client-generated id). Without server support do not auto-retry POSTs.

## Offline and connectivity

- `connectivity_plus` indicates interface state only; treat as hint to trigger sync, not as truth.
- When a request fails with `NetworkFailure`: reads show cached data with a stale banner; writes go to the outbox (persistence skill) instead of failing the UI.
- Resume on app foreground (`AppLifecycleListener(onResume:)`) and connectivity regain, with backoff and jitter to avoid thundering herd.

## Rate limits and circuit breaking

Respect 429 globally: store `blockedUntil` per host/route in the client; short-circuit calls with `RateLimitedFailure` until then. After N consecutive 5xx within a window, open a circuit for 30–60 s for non-critical background calls.

## Testing

| Case | Assertion |
|---|---|
| 5 parallel requests with expired token | refresh endpoint called once; all succeed with new token |
| Refresh returns 401 | tokens cleared, `onSessionExpired` once, original 401 propagates |
| Refresh network error | tokens kept, no sign-out |
| 503 then 200 on GET | success after one retry; POST without key → no retry |
| 429 with Retry-After: 2 | delay ≥2 s (use fake clock/`fakeAsync`) |
| Cancel during backoff | no further call |

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Infinite refresh loop | refresh call goes through auth interceptor | separate client / `auth:false` |
| Users logged out on flaky network | any refresh error clears session | clear only on permanent rejection |
| Replay fails "stream already listened" | multipart body reused | rebuild request or refresh earlier |
| Double-charge on retry | POST retried without key | idempotency key or no retry |
| Thundering herd after outage | fixed retry delay | jitter, cap |
| Two refreshes race | per-request completers | single `Completer` guarded |

## Checklist

- [ ] Single-flight refresh with permanent vs transient handling
- [ ] Refresh client separate from main client
- [ ] Retries limited to idempotent calls; backoff + jitter + Retry-After
- [ ] Idempotency keys persisted with queued writes
- [ ] Concurrency and failure tests for the interceptors
