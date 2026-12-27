# Async patterns for Flutter apps

Read when: implementing debounce, throttle, cancellation, retry, "latest wins" requests, parallel loading, or fixing races and double submits.
Targets: Dart 3.14, `dart:async`, `package:async` (CancelableOperation, StreamGroup), `stream_transform` (verify current versions with `dart pub add`).

## Pattern table

| Need | Pattern |
|---|---|
| Search-as-you-type | debounce 300 ms + cancel stale + ignore out-of-order |
| Button double tap | disable while pending, or in-flight guard |
| Parallel loads | `(a(), b()).wait` records; partial failure: `eagerError: false` with `Future.wait` |
| Timeout | `.timeout(d, onTimeout: ...)` (does not cancel the underlying work) |
| Retry | bounded exponential backoff + jitter, only idempotent/transient errors |
| Cancel | `CancelableOperation` (package:async), Dio `CancelToken`, `StreamSubscription.cancel` |
| Poll | `Stream.periodic` or `Timer.periodic`; stop when not visible/foreground |

## Debounce with latest-wins

```dart
class Debouncer {
  Debouncer(this.delay);
  final Duration delay;
  Timer? _t;
  void run(void Function() f) { _t?.cancel(); _t = Timer(delay, f); }
  void dispose() => _t?.cancel();
}

class SearchController {
  int _seq = 0;
  Future<List<Item>> search(String q) async {
    final mine = ++_seq;
    final res = await repo.search(q);
    if (mine != _seq) throw const StaleRequest(); // or return previous; caller ignores
    return res;
  }
}
```
With streams: `queryStream.debounce(const Duration(milliseconds: 300)).distinct().switchMap(repo.search)` (`stream_transform`: `debounce`, `switchMap`; verify names). With Riverpod: use `ref.onDispose` to cancel a Dio token inside the provider, so provider invalidation cancels the request.

## In-flight guard / single-flight

```dart
Future<T> once<T>(Future<T> Function() f) => _inflight[key] ??= f().whenComplete(() => _inflight.remove(key));
final _inflight = <Object, Future<Object?>>{};   // key by request signature
```
Use for token refresh (one refresh, many waiters), repeated identical GETs, double submit.

## Retry with backoff

```dart
Future<T> retry<T>(Future<T> Function() f, {int max = 3, bool Function(Object)? when}) async {
  var delay = const Duration(milliseconds: 300);
  for (var i = 0;; i++) {
    try { return await f(); }
    catch (e) {
      if (i >= max - 1 || !(when?.call(e) ?? e is TimeoutException || e is SocketException)) rethrow;
      await Future<void>.delayed(delay + Duration(milliseconds: Random().nextInt(150)));
      delay *= 2;
    }
  }
}
```
Never retry non-idempotent POSTs without an idempotency key. Do not retry 4xx except 408/429 (honor `Retry-After`).

## Cancellation (cooperative)

```dart
final op = CancelableOperation.fromFuture(slowCall(), onCancel: () => token.cancel());
// dispose: op.cancel();
```
Dart futures cannot be killed: check a flag or token between steps. Isolates are killed with `isolate.kill(priority: Isolate.immediate)`.

## Stream plumbing

| Task | Code |
|---|---|
| Merge | `StreamGroup.merge([a, b])` (package:async) |
| Combine latest | `rxdart` `CombineLatestStream` or Riverpod providers watching each other |
| Broadcast | `stream.asBroadcastStream()` once; late listeners miss events |
| Controller | `StreamController<T>.broadcast()`; always `close()` in dispose; check `isClosed` before `add` |
| Backpressure | `pause()/resume()` the subscription, or `asyncMap` (sequential) over `map` |
| Errors | `handleError`, or `try { await for (...) {} } catch`; one error terminates `await for` |
| One value | `await stream.first` (throws if empty), `firstOrNull` extension in newer SDK (verify) |

`await for` inside `initState` is a leak: use `listen` + store the subscription, or `StreamBuilder`.

## Zones and global error hooks

```dart
void main() {
  runZonedGuarded(() async {
    WidgetsFlutterBinding.ensureInitialized();
    FlutterError.onError = reportFlutterError;
    PlatformDispatcher.instance.onError = (e, s) { report(e, s); return true; };
    runApp(const App());
  }, report);
}
```
Initialise bindings and `runApp` in the same zone (else "Zone mismatch"). `PlatformDispatcher.onError` is the current catch-all for uncaught async errors; keep `runZonedGuarded` only if needed for `print` capture (verify). Isolate errors: `Isolate.current.addErrorListener`.

## Testing async

| Case | Tool |
|---|---|
| Time | `fakeAsync((async) { ...; async.elapse(...); })` (package:fake_async) or `tester.pump(duration)` |
| Streams | `expectLater(stream, emitsInOrder([...]))`, `emitsDone`, `neverEmits` |
| Completer-controlled futures | `Completer<T>()` to hold a request in flight and assert loading state |
| Unawaited errors | `runZonedGuarded` in test or `expectLater(future, throwsA(isA<X>()))` |

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| "setState() called after dispose" | await finished after unmount | `if (!mounted) return;` / cancel |
| "Looking up a deactivated widget's ancestor" | `context` after await | `if (!context.mounted) return;` |
| Event lost | broadcast stream subscribed late | use replay (`BehaviorSubject`) or cache last value |
| Stream stuck after error | `cancelOnError: true` default for `await for` | handle per event with try/catch inside `map` |
| UI shows old results | out-of-order responses | sequence id / switchMap |
| Timer fires in tests forever | uncancelled periodic timer | cancel in dispose; `fakeAsync` |
| `Bad state: Cannot add new events after calling close()` | controller closed | guard with `isClosed` |

## Checklist

- [ ] Every Timer/subscription/controller has an owner that disposes it
- [ ] Stale-response protection on type-ahead and pull-to-refresh
- [ ] Retries bounded, jittered, idempotent only
- [ ] Global error hooks installed once, same zone as `runApp`
