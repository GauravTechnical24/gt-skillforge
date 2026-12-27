# Native crash, ANR and symbolication

Read when: the app crashes natively (Android tombstone/ANR, iOS crash log), Dart stack traces are unreadable (obfuscated), or a release-only crash needs symbolication.
Targets: Flutter 3.50, Android Studio, Xcode 27. Sources: docs.flutter.dev/deployment/obfuscate, firebase.google.com/docs/crashlytics (verify).

## Symbolicate Dart traces (obfuscated release)

```bash
flutter build appbundle --release --obfuscate --split-debug-info=build/symbols/1.4.0+27
flutter symbolize -i crash.txt -d build/symbols/1.4.0+27
```
Keep `build/symbols/<version+build>/` per release in secure storage (CI artifact + vault); without it traces are unrecoverable. Upload to the crash tool in the same CI job: Crashlytics `firebase crashlytics:symbols:upload --app=<appId> build/symbols`, Sentry `dart run sentry_dart_plugin` (see the observability skill).
Crash trace lines like `#00 abs 000000b6 virt 0000... _kDartIsolateSnapshotInstructions+0x...` = obfuscated AOT; need the symbols file matching the exact build.

## Android

| Source | Command / tool |
|---|---|
| Logs | `adb logcat -d -b crash`, `adb logcat *:E`, filter `-s flutter,DEBUG,AndroidRuntime` |
| Native crash | tombstone in logcat `DEBUG:`; symbolicate `ndk-stack -sym <obj dir> < log.txt` or `llvm-symbolizer`; Flutter engine symbols: `flutter/bin/cache/artifacts/engine/android-*/symbols.zip` (match engine hash from `flutter --version`) |
| ANR | `adb pull /data/anr/` (rooted/debug) or Play Console vitals traces; main thread blocked: look for plugin sync IO, `runBlocking`, platform channel handler doing work on main |
| Process death | enable "Don't keep activities" in dev options; verify state restoration |
| OOM | `adb shell dumpsys meminfo`, heap dump from Android Studio |
| R8 breakages | release only: `ClassNotFoundException`/`NoSuchMethodError`; add keep rules; `mapping.txt` + `retrace` to read traces |
| Play vitals | crash clusters, ANR rate; bad-behaviour thresholds (user-perceived crash ≥1.09 %, ANR ≥0.47 % overall: verify current values) affect discoverability |

Attach debugger to Kotlin code in a Flutter app: Android Studio "Attach Debugger to Android Process" (native only) while `flutter run` handles Dart; both can run simultaneously.

## iOS

| Source | Tool |
|---|---|
| Console | Xcode debug console, `xcrun simctl spawn booted log stream --predicate 'process == "Runner"'` |
| Crash logs | Xcode Organizer → Crashes; device Console.app; `.ips` files |
| Symbolicate | upload dSYMs (Flutter build outputs `Runner.app.dSYM` in the archive); Xcode does it automatically for archives; Crashlytics `upload-symbols` script in build phase |
| Debug native | Run from Xcode with scheme Debug; set breakpoints in Swift; LLDB `bt`, `po`; Address/Thread Sanitizer, Main Thread Checker |
| Hangs | Instruments Hangs; Organizer → Hang Rate |
| Memory | Instruments Allocations/VM Tracker; jetsam events in logs |
| Signal `EXC_BAD_ACCESS` in FFI | dangling pointer: lifetime/finalizer bug |

Dart in an Xcode run: `flutter attach` or run from Xcode and `flutter attach --debug-url`.

## Dart-level production crash triage

1. Group by fingerprint in the crash tool; sort by users affected.
2. Check release/build, OS, device, flavor, locale, free memory, breadcrumbs.
3. Reproduce on same OS + build mode; `adb shell cmd ...` or device farm for exotic devices.
4. Fix, add a test, mark resolved in the next release; verify trend after rollout.
5. Non-fatal logging: `recordError(e, st, fatal: false)` for handled-but-unexpected states.

## Bisect a regression

```
git bisect start <bad> <good>
git bisect run sh -c 'flutter test test/x_test.dart'
```
For device-only bugs bisect by build artifact (CI keeps every build) and install with `adb install`.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Traces unsymbolicated | wrong/missing symbols; build number mismatch | store per-build symbols; CI upload |
| Crash only on one OEM | vendor WebView/Camera quirk | device lab, guard plugin call, report to plugin |
| iOS crash without logs | extension/background launch | Organizer logs, MetricKit |
| ANR with Flutter on startup | blocking work in `Application.onCreate`/plugin init | move to background, defer |

## Checklist

- [ ] Symbols archived and uploaded for every release
- [ ] Repro on release mode attempted
- [ ] Fix includes regression test or documented why not
