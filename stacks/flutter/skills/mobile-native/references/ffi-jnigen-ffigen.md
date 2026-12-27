# FFI, ffigen, jnigen and native assets

Read when: calling C/C++/Rust, Objective-C/Swift or Java/Kotlin APIs directly from Dart, bundling native libraries with `hook/build.dart`, or fixing `dart:ffi` crashes.
Targets: Dart 3.14 / Flutter 3.50 (native interop declared stable in 3.50: FFIgen/JNIgen). Packages: `ffi`, `ffigen`, `jni`, `jnigen`, `hooks`, `native_toolchain_c`, `code_assets` (verify versions and API names). Source: dart.dev/interop/c-interop, dart.dev/interop/java-interop, docs.flutter.dev/interop.

## Choose

| Target | Tool |
|---|---|
| C API (own lib or system) | `dart:ffi` + `ffigen` bindings |
| Rust | `flutter_rust_bridge` (high level, verify) or C ABI + ffigen; `cargokit` builds |
| Objective-C / Swift (via @objc) APIs | `ffigen` ObjC mode; Swift needs an `@objc` wrapper or `swift2objc` (verify) |
| Java / Kotlin on Android | `jnigen` (+ `jni` runtime) |
| Small typed call surface, platform UI-thread | Pigeon (see pigeon reference) |
| Web | JS interop: `dart:js_interop`, `package:web` |

## ffigen

`ffigen.yaml`:
```yaml
name: NativeLib
description: Bindings for libfoo
output: lib/src/foo_bindings.g.dart
headers:
  entry-points: ['src/foo.h']
  include-directives: ['src/foo.h']
ffi-native:                # generates @Native external functions (works with native assets)
  assetId: package:my_pkg/foo
```
Run `dart run ffigen`. Needs LLVM/libclang installed on the dev machine (CI: `apt install libclang-dev`, verify). Commit generated bindings.

```dart
@Native<Int32 Function(Int32, Int32)>(symbol: 'foo_add')
external int fooAdd(int a, int b);

String hello() {
  final p = 'world'.toNativeUtf8();       // package:ffi
  try { return fooGreet(p).cast<Utf8>().toDartString(); } finally { malloc.free(p); }
}
```
Memory: `using((arena) { final p = 'x'.toNativeUtf8(allocator: arena); ... })` frees everything at scope end. Attach `NativeFinalizer` for native-owned objects; copy data out before freeing; never hold `Pointer` after free. Strings are UTF-8; structs via `Struct` subclasses (generated). Callbacks to Dart: `NativeCallable.listener` (async, any thread) / `NativeCallable.isolateLocal` (sync, same thread); close with `.close()`.

Blocking native calls: run in an isolate (`Isolate.run`) to keep the UI free. FFI calls are synchronous.

## Native assets (build hooks)

Replace hand-written CMake/Gradle/Podspec plumbing: a package declares `hook/build.dart`:
```dart
import 'package:hooks/hooks.dart';
import 'package:native_toolchain_c/native_toolchain_c.dart';
import 'package:code_assets/code_assets.dart';

void main(List<String> args) async {
  await build(args, (input, output) async {
    final builder = CBuilder.library(name: 'foo', assetName: 'src/foo_bindings.g.dart', sources: ['src/foo.c']);
    await builder.run(input: input, output: output);
  });
}
```
Exact API names changed across releases (verify against pub.dev docs of `hooks`/`native_toolchain_c`). Dart/Flutter builds compile for each target arch automatically; `flutter build` needs a C toolchain (NDK, Xcode, MSVC/clang). Use prebuilt binaries by downloading in the hook for packages that should not require a compiler (verify pattern). Link to the symbol by `assetId` through `@Native`.

## jnigen (Android Java/Kotlin)

`jnigen.yaml`:
```yaml
android_sdk_config:
  add_gradle_deps: true
  android_example: 'example/'
source_path: ['android/src/main/kotlin']      # or use `classes:` + Maven `maven_downloads`
output:
  dart: { path: lib/src/bindings/, structure: single_file }
classes: ['com.example.Foo', 'android.os.Build']
```
`dart run jnigen --config jnigen.yaml`. Runtime:
```dart
final sdk = Build.VERSION.SDK_INT;                 // generated binding for android.os.Build
final ctx = Jni.androidApplicationContext;
Jni.initDLApi();   // desktop/test: Jni.spawn(...)
```
Rules: Kotlin sources need `-Xjvm-default` friendly signatures; suspend functions are not bound: wrap in a Java-callable API. Release references: `.release()` or use `using((arena) { ... })` with `.releasedBy(arena)`. Proguard/R8: keep classes accessed via JNI (`-keep class com.example.Foo { *; }`). Calls run on the calling Dart thread; UI APIs need the main thread (post via `Handler` in native glue).

## Pigeon vs FFI trade-off

| | Pigeon | FFI / jnigen |
|---|---|---|
| Thread | platform main thread by default | calling thread (sync) |
| Overhead | message codec, async | near-zero |
| Bindings | hand-written native implementation | generated from header/class |
| Hot reload/test | mockable at interface | needs native library in tests |
| Web | not applicable | not applicable |

## Testing

Unit-test Dart wrappers with a fake interface. Test the native lib itself with its own harness (CTest/GoogleTest/Rust tests). `dart test` can load the library for pure-Dart FFI packages when hooks build it (`dart test` runs hooks; verify). CI matrix per OS/arch.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `Invalid argument(s): Failed to lookup symbol` | symbol stripped/not exported/C++ mangling | `extern "C"`, visibility attribute, keep in linker script |
| Release crash only | tree shaken/stripped symbol on iOS | static link + `-force_load`/`__attribute__((used))` |
| Segfault | use after free, wrong struct layout/packing | check `@Packed`, sizes, lifetimes |
| `dlopen failed: library not found` | ABI missing/wrong path | build all ABIs; `System.loadLibrary` order |
| UI freeze | sync native call on UI isolate | isolate |
| 16 KB page size warning on Android 15+ | NDK < r28 alignment | rebuild with `-Wl,-z,max-page-size=16384` (verify) |
| Leaks | missing `free`/`release` | arenas, finalizers |

## Checklist

- [ ] Bindings generated, committed, regeneration documented
- [ ] Every allocation freed or arena/finalizer-managed
- [ ] Native libs built for all shipped ABIs/archs
- [ ] Blocking calls off the UI isolate; R8/strip rules verified in release
