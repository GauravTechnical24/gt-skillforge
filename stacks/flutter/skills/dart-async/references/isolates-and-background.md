# Isolates, background work and heavy compute

Read when: moving CPU work off the UI isolate, building a worker, passing data between isolates, scheduling OS background tasks, or hitting "binding not initialised" in a background isolate.
Targets: Dart 3.14, Flutter 3.50. Sources: dart.dev/language/concurrency, docs.flutter.dev/perf/isolates.

## Choosing a mechanism

| Work | Use |
|---|---|
| One-off, <5 s, pure data in/out | `Isolate.run(() => f(arg))` |
| Repeated, same worker, messages | long-lived isolate: `Isolate.spawn` + ports, or `package:isolate` / `IsolateNameServer` |
| Many tiny tasks | do not isolate; batch into one message |
| Needs plugins/platform channels | background isolate with `BackgroundIsolateBinaryMessenger.ensureInitialized` |
| App not running (sync, uploads, reminders) | OS scheduler: WorkManager (Android), BGTaskScheduler (iOS) via a plugin (`workmanager`, verify), not isolates |
| Long download/upload | platform background transfer (`background_downloader`, verify) |
| Web | no isolates: web workers, chunking with `await Future.delayed(Duration.zero)` yields |

## Isolate.run done right

```dart
Future<List<Product>> parseProducts(String body) =>
    Isolate.run(() => _parse(body));            // closure captures only `body`

List<Product> _parse(String body) => (jsonDecode(body) as List)
    .map((e) => Product.fromJson(e as Map<String, Object?>)).toList();
```
Capturing `this`, a `Ref`, or a widget drags its object graph or fails with `Illegal argument in isolate message`. Use top-level/static functions. Exceptions thrown in the closure rethrow in the caller. Large results are moved, not copied, only for `TransferableTypedData`; otherwise object graphs are copied (cost grows with size).

## Worker isolate with request/response

```dart
class Worker {
  Worker._(this._send, this._events);
  final SendPort _send;
  final Stream<dynamic> _events;
  static Future<Worker> start() async {
    final rp = ReceivePort();
    await Isolate.spawn(_entry, rp.sendPort);
    final events = rp.asBroadcastStream();
    final send = await events.first as SendPort;
    return Worker._(send, events);
  }
  static void _entry(SendPort main) {
    final rp = ReceivePort();
    main.send(rp.sendPort);
    rp.listen((m) {
      final (int id, String input) = m as (int, String);
      main.send((id, heavy(input)));
    });
  }
  int _id = 0;
  Future<String> run(String input) async {
    final id = _id++;
    _send.send((id, input));
    final res = await _events.firstWhere((m) => m is (int, String) && m.$1 == id) as (int, String);
    return res.$2;
  }
}
```
Records are sendable. Add shutdown (`isolate.kill`, `receivePort.close`) and error port (`onError:`) in real code.

## Sendable types

Sendable: null, bool, num, String, List/Map/Set of sendable, records, TypedData, SendPort, `Capability`, simple class instances (fields sendable). Not sendable: closures capturing unsendable state, `ReceivePort`, sockets, `Finalizable`/FFI native handles (pointers are ints: pass addresses, not `Pointer` objects unless documented).

## Background isolate + plugins

```dart
final token = RootIsolateToken.instance!;
await Isolate.run(() async {
  BackgroundIsolateBinaryMessenger.ensureInitialized(token);
  final prefs = await SharedPreferencesAsync(); // plugin must support background isolates (verify per plugin)
});
```
Plugins storing static state (e.g. old `SharedPreferences` caches) may show stale values across isolates: use async/cache-less APIs or a DB with its own cross-isolate support (Drift `DriftIsolate`, verify).

## OS background tasks

| Platform | Constraint |
|---|---|
| Android | WorkManager: min 15 min periodic, constraints (network, charging), expedited work for short tasks; foreground service types declared; Doze defers |
| iOS | `BGTaskScheduler` (refresh ~30 s, processing minutes), system decides timing; silent push is best-effort |
Entry point needs `@pragma('vm:entry-point')` on a top-level function so tree shaking keeps it (also for `--obfuscate`). It runs a fresh Dart VM: re-initialise DI, Firebase, DB; never touch UI state. Log to a file/crash reporter, because nobody watches.

## Measuring

DevTools CPU profiler → check "Run on UI isolate" hot frames; `Timeline.startSync('parse')` for custom spans; compare frame times before/after in profile mode on a mid-range Android. A worker pays ~5-20 ms startup plus copy time: only worth it when work > ~8 ms.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `Illegal argument in isolate message: object is unsendable` | closure captured a widget/ref/socket | top-level function + plain args |
| `Binding has not yet been initialized` in worker | plugin without token | `ensureInitialized(token)` |
| `MissingPluginException` in background task | plugin not registered in the headless engine | use plugin's documented background setup; register callback entrypoint |
| Task never runs on iOS | simulated/unsupported scheduling | test on device, `e -l objc` debug triggers (verify) |
| Isolate leak | never killed/ports open | `kill`, close ports in dispose |
| Slower after isolate | small job, big copy | keep on main; batch |

## Checklist

- [ ] Profiled first; worker only for work >8 ms
- [ ] Entry functions top-level, `@pragma('vm:entry-point')` where OS-invoked
- [ ] Ports closed and isolates killed on dispose
- [ ] Web path considered
