---
name: mobile-native
description: Use to call platform APIs from Flutter or add plugins: Pigeon, MethodChannel, FFIgen/JNIgen, permissions, background work, push, widgets, platform views.
---

# Native Integration

Prefer, in order: a well-maintained plugin → Pigeon (typed channel) → FFIgen/JNIgen (direct interop, stable in Flutter 3.50) → hand-written `MethodChannel`.

## Steps

1. State what the platform API must do and the minimum OS on each platform. Check whether a maintained plugin exists (pub.dev score, last release, platforms, open issues, license) before writing native code.
2. Define a small typed contract (Pigeon). Errors cross the boundary as typed codes, not strings. Dart wraps it behind a repository/service interface so it can be faked.
3. Implement per platform: Kotlin (coroutines, lifecycle-aware) and Swift (Swift 6 concurrency, `@MainActor` for UI). Do not block the platform main thread.
4. Permissions: manifest/Info.plist declarations and usage strings; request in context; handle denied, limited, restricted.
5. Lifecycle: clean up observers, streams, and channels on detach; survive process death and background kill; Android foreground service types and WorkManager for background; iOS background modes and BGTaskScheduler.
6. Test: Dart unit with a fake; native unit tests; real-device manual test for hardware or OS features; test denied-permission and unsupported-OS paths.
7. Build both platforms and report which were not run.

## Rules

- Do not import an Android or iOS API above the min SDK without a version check and fallback.
- No secrets or PII in channel logs. No UI work from background threads.
- Federated plugin layout if publishing; keep platform code minimal and documented.

Read `android-native` and `ios-native` for platform specifics, and `flutter-dart/references/versions.md` for toolchain minimums.
