---
name: mobile-debug
description: Use to diagnose crashes, wrong behavior, layout overflow, build or dependency failures: reproduce, isolate, fix root cause, add a regression test.
---

# Debugging and Bug Fixing

Evidence before edits. Do not guess-and-patch.

## Loop

1. **Reproduce:** exact steps, platform, OS/device, build mode, version. Use `.ai/templates/bug-report.md` (if present) if details are missing. If it cannot be reproduced, say what was tried.
2. **Read the first error**, not the last: top of stack trace, first compile error, first red line. Filter output (`| head -n 60`).
3. **Isolate:** narrow to a layer (UI, state, repository, service, platform). `git bisect` or revert-test if it is a regression.
4. **Hypothesize** one cause, then test it with a log, breakpoint, or minimal test. Change one thing at a time.
5. **Fix the root cause** minimally. No unrelated cleanup.
6. **Regression test** that fails before and passes after.
7. **Validate** with `mobile-test`; report cause, fix, evidence, residual risk.

## Common mobile causes

- **Flutter:** overflow (unbounded constraints; wrap in `Expanded`/`Flexible`/scrollable); `setState` after dispose (`mounted`); `BuildContext` across async gap (`context.mounted`); provider read in build; missing `await`; hot reload hiding init bugs (do a full restart); platform channel not registered after plugin add (rebuild).
- **Build (Flutter 3.50):** AGP/Gradle/KGP below minimums (AGP ≥9.1.1, Gradle ≥9.3.1, KGP ≥2.4.10, JDK 17), AGP 10+ rejected; `flutter clean && flutter pub get`; `pod install --repo-update`; Swift Package Manager is default on iOS; stale DerivedData.
- **Android:** ANR from main-thread work; process death losing state; manifest merge errors; R8 stripping (add keep rules); foreground service type missing.
- **iOS:** scene lifecycle missing (iOS 27 SDK requires it); signing/provisioning; main-actor violations in Swift 6; missing privacy usage strings crash on permission use.
- **Dependencies:** `flutter pub deps`, `flutter pub outdated`, resolve with the minimal version bump; never override blindly.

## Tools

`flutter run -v`, DevTools (inspector, performance, memory, network), `adb logcat -d | grep -i <tag>`, Android Studio Profiler, Xcode Instruments, `flutter analyze`.

## Output

```
Cause: <root cause, with path:line>
Evidence: <log/test/repro>
Fix: <what changed>
Regression test: <path>
Checks: <commands + results>
```

## References

| File | Read when |
|---|---|
| `references/flutter-error-catalog.md` | a framework exception, overflow, lifecycle or plugin error message |
| `references/build-and-dependency-failures.md` | pub, Gradle, Xcode, CocoaPods/SwiftPM or CI-only build failures |
| `references/native-crash-debugging.md` | native crash, ANR, obfuscated or unsymbolicated traces |
