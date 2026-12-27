# Pigeon and MethodChannel/EventChannel

Read when: adding typed Dart⇄Kotlin/Swift calls, streaming native events, or maintaining old MethodChannel code.
Targets: `pigeon` (dev dependency; verify current major with `dart pub add --dev pigeon`), Flutter 3.50. Source: pub.dev/packages/pigeon, docs.flutter.dev/platform-integration/platform-channels.

## Decision

| Need | Use |
|---|---|
| Few typed calls, both directions | Pigeon `@HostApi` / `@FlutterApi` |
| Native event stream | Pigeon `@EventChannelApi` (verify availability in your version) or `EventChannel` |
| Call a C library | FFI (see ffi reference) |
| Call large Java/Kotlin or ObjC/Swift API surface | jnigen / ffigen |
| One-off prototype | raw `MethodChannel` |

## Pigeon definition

`pigeons/device_api.dart` (outside `lib/`):
```dart
import 'package:pigeon/pigeon.dart';

@ConfigurePigeon(PigeonOptions(
  dartOut: 'lib/src/messages.g.dart',
  dartOptions: DartOptions(),
  kotlinOut: 'android/app/src/main/kotlin/com/example/app/Messages.g.kt',
  kotlinOptions: KotlinOptions(package: 'com.example.app'),
  swiftOut: 'ios/Runner/Messages.g.swift',
  dartPackageName: 'my_app',
))
enum Battery { unknown, charging, discharging }

class DeviceInfo {
  DeviceInfo({required this.model, required this.sdk, this.battery = Battery.unknown});
  String model; int sdk; Battery battery;
}

@HostApi()
abstract class DeviceApi {
  DeviceInfo getInfo();
  @async
  bool vibrate(int millis);
}

@FlutterApi()
abstract class DeviceEvents {
  void onBatteryChanged(Battery state);
}
```
Generate: `dart run pigeon --input pigeons/device_api.dart`. Commit the generated files (they are reviewed artefacts) and re-run on every contract change; CI checks `git diff --exit-code` after generation.

## Native implementation

Kotlin (`MainActivity` or plugin `onAttachedToEngine`):
```kotlin
class DeviceApiImpl(private val ctx: Context) : DeviceApi {
  override fun getInfo() = DeviceInfo(Build.MODEL, Build.VERSION.SDK_INT.toLong())
  override fun vibrate(millis: Long, callback: (Result<Boolean>) -> Unit) {
    try { /* ... */ callback(Result.success(true)) }
    catch (e: SecurityException) { callback(Result.failure(FlutterError("permission_denied", e.message, null))) }
  }
}
// configureFlutterEngine:
DeviceApi.setUp(flutterEngine.dartExecutor.binaryMessenger, DeviceApiImpl(applicationContext))
```
Swift:
```swift
final class DeviceApiImpl: DeviceApi {
  func getInfo() throws -> DeviceInfo { DeviceInfo(model: UIDevice.current.model, sdk: Int64(ProcessInfo.processInfo.operatingSystemVersion.majorVersion), battery: .unknown) }
  func vibrate(millis: Int64, completion: @escaping (Result<Bool, Error>) -> Void) { completion(.success(true)) }
}
// FlutterImplicitEngineDelegate / plugin registration: DeviceApiSetup.setUp(binaryMessenger: messenger, api: DeviceApiImpl())
```
With UIScene lifecycle on Flutter 3.50, register where Flutter's current iOS guide says (engine/plugin registrant callback): verify against docs.flutter.dev/platform-integration/ios/ios-latest.

Dart:
```dart
final api = DeviceApi();
final info = await api.getInfo();
try { await api.vibrate(200); } on PlatformException catch (e) { if (e.code == 'permission_denied') {...} }
```
Wrap in an interface and map exceptions to domain failures: `abstract interface class DeviceService`.

## Rules

- Supported types: null, bool, int (64-bit), double, String, Uint8List/Int32List/Int64List/Float64List, List, Map, enums, data classes. No sealed classes unless the pigeon version supports them (verify). Keep messages flat and small.
- Errors: `FlutterError(code, message, details)` with a stable code set; never throw raw exceptions or strings.
- Threading: handlers run on the platform main thread: offload I/O to coroutines/`DispatchQueue`, reply on any thread for Kotlin async (callbacks are thread-safe through the messenger's task queue; verify). Use `@TaskQueue(type: TaskQueueType.serialBackgroundThread)` on host methods for background handling (verify).
- Version both sides together; the generated code embeds the channel name with a suffix: a mismatched app/native pair fails with `channel-error`.
- Background isolates: call with `BackgroundIsolateBinaryMessenger` initialised.
- Never log payloads containing PII.

## Raw channels (maintenance)

```dart
const ch = MethodChannel('com.example.app/native');
final v = await ch.invokeMethod<int>('battery');
```
Name channels with reverse-DNS prefix; one channel per feature; `invokeMapMethod` for maps; handle `MissingPluginException` (web/desktop/tests). EventChannel:
```dart
static const _events = EventChannel('com.example.app/battery');
Stream<int> get levels => _events.receiveBroadcastStream().map((e) => e as int);
```
Native `StreamHandler.onListen/onCancel` must start/stop observers: leaks otherwise.

## Testing

Dart: fake `DeviceApi` (generated class has a test-friendly `DeviceApi` abstraction only for FlutterApi; wrap host API behind your interface and fake that). Native: unit-test `DeviceApiImpl` with JUnit/XCTest (inject Context/system services). Verify end-to-end on device for each platform at min and max OS.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `channel-error: Unable to establish connection on channel` | `setUp` not called / engine not ready / generated code mismatch | call in `configureFlutterEngine`; regenerate |
| `MissingPluginException` after adding plugin | hot restart | full rebuild |
| Large payloads slow | copying through codec | pass file path/URI, or use FFI/TypedData |
| Int overflow on iOS | Int64 vs Int | use `Int64` in Swift |
| ANR | blocking handler on main | background queue |
| Events keep coming after screen closed | no `onCancel` cleanup | unregister observer |

## Checklist

- [ ] Contract file reviewed; generated code committed, regeneration checked in CI
- [ ] Error codes enumerated and mapped to domain failures
- [ ] Both platforms implemented or explicit `unsupported` result
- [ ] Interface wrapper + fake exists
