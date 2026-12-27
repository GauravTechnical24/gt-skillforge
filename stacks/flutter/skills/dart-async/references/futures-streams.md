# Futures and Streams

## fut-mounted — CRITICAL
Incorrect:
```dart
onPressed: () async { await repo.save(); Navigator.of(context).pop(); }
```
Correct:
```dart
onPressed: () async {
  await repo.save();
  if (!context.mounted) return;
  Navigator.of(context).pop();
}
```

## fut-parallel — HIGH
```dart
final (user, orders) = await (api.user(), api.orders()).wait; // fails fast, typed
```
Use `Future.wait(..., eagerError: true)` for lists. Use `Future.any` for races; remember losers keep running.

## fut-error-zones — HIGH
Uncaught async errors never reach `try/catch` around the call site if the Future is not awaited.
```dart
void main() {
  FlutterError.onError = reportFlutterError;
  PlatformDispatcher.instance.onError = (e, st) { report(e, st); return true; };
  runApp(const App());
}
```
Prefer `PlatformDispatcher.onError` over `runZonedGuarded` on current Flutter.

## fut-retry — HIGH
Retry only idempotent calls, with exponential backoff + jitter, max 3, never on 4xx except 408/429.
```dart
Future<T> retry<T>(Future<T> Function() f, {int max = 3}) async {
  for (var i = 0;; i++) {
    try { return await f(); }
    catch (e) {
      if (i >= max - 1 || !_retryable(e)) rethrow;
      await Future<void>.delayed(Duration(milliseconds: 200 * (1 << i) + Random().nextInt(100)));
    }
  }
}
```

## str-subscription — CRITICAL
Incorrect: `stream.listen(...)` in `build()` or without storing the subscription.
Correct:
```dart
late final StreamSubscription<int> _sub;
@override void initState() { super.initState(); _sub = s.listen(_on); }
@override void dispose() { _sub.cancel(); super.dispose(); }
```
In widgets prefer `StreamBuilder` (or a Riverpod `StreamProvider`) so lifecycle is automatic. Broadcast streams only when there are several listeners.

## str-debounce — HIGH
Search-as-you-type: debounce 300 ms + cancel previous request.
```dart
Timer? _t;
void onChanged(String q) { _t?.cancel(); _t = Timer(const Duration(milliseconds: 300), () => search(q)); }
```
Cancel `_t` in `dispose`. Use `distinct()` and `switchMap`-style latest-wins logic (`stream_transform`/`rxdart` only if already a dependency).

## str-async-gen — MEDIUM
`async*` for paged or progress streams; always handle cancellation (generator stops when the listener cancels). Do not `yield` inside a `try` that swallows `CancellationException`-like errors.

## str-sink-close — HIGH
`StreamController` must be closed (`close_sinks` lint); expose `Stream`, not the controller. `StreamController.broadcast` does not buffer: late listeners miss events.
