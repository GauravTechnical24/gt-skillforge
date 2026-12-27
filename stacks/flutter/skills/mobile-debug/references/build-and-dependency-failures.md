# Build and dependency failure playbook

Read when: `flutter build`/`pub get`/Gradle/Xcode/CocoaPods/SwiftPM fails, or CI builds differ from local.
Targets: Flutter 3.50 (AGP ≥9.1.1, Gradle ≥9.3.1, KGP ≥2.4.10, JDK 17; iOS min 15, SwiftPM default). Source: docs.flutter.dev/release/breaking-changes/android-build-tool-minimum-versions.

## Triage order

1. `flutter doctor -v` (toolchain, licenses: `flutter doctor --android-licenses`).
2. `flutter clean && flutter pub get` (resets `build/`, `.dart_tool`).
3. Android: `cd android && ./gradlew --stop && ./gradlew :app:assembleDebug --stacktrace --info`; iOS: open `ios/Runner.xcworkspace` in Xcode and read the Report navigator.
4. Compare with a known-good state: `git stash`, same Flutter version (`flutter --version`), `pubspec.lock` unchanged.
5. Search the first `FAILURE: Build failed with an exception` / first `error:` line, ignore later ones.

## Dart/pub

| Symptom | Fix |
|---|---|
| `version solving failed` | read the "because X depends on Y" chain; upgrade the package pinning the old one; `flutter pub upgrade --major-versions <pkg>`; last resort `dependency_overrides` (temporary, with a comment and issue link) |
| `The current Dart SDK version is X, requires ^Y` | upgrade Flutter or pin older package version |
| `Could not find package` | typo, private host, `publish_to`, offline mirror |
| `Git dependency` fails in CI | deploy key, pin to commit `ref:` |
| `pub get` modifies lock in CI | use `flutter pub get --enforce-lockfile` (verify flag) or `--no-example`; commit lock |
| Analyzer errors in generated code | run `dart run build_runner build --delete-conflicting-outputs` |

## Android / Gradle

| Symptom | Cause | Fix |
|---|---|---|
| `Unsupported class file major version` | JDK too new/old | JDK 17; `flutter config --jdk-dir`, `JAVA_HOME` |
| `Plugin [id: 'com.android.application'] was not found` / `Could not resolve com.android.tools.build:gradle` | AGP version missing/too old | align `settings.gradle(.kts)` plugins block with Flutter template (AGP 9.x) |
| `Your project requires a newer version of the Kotlin Gradle plugin` | KGP below plugin need | bump KGP (≥2.4.10) |
| `Minimum supported Gradle version is X` | wrapper old | `distributionUrl` in `gradle-wrapper.properties` |
| `Namespace not specified` | old plugin w/o `namespace` under AGP 8+/9 | upgrade plugin; patch fork temporarily |
| `Execution failed for task ':app:checkDebugAarMetadata'` | dependency needs higher compileSdk | raise `compileSdk` (37 allowed) |
| `Duplicate class` | two libs bundle same classes | exclude via `configurations.all { exclude ... }`, align versions |
| `Manifest merger failed` | conflicting attrs | `tools:replace`, `tools:node`; read merged manifest in AS |
| `R8: Missing class` | optional dependency absent | add `-dontwarn` from `missing_rules.txt`, or keep rules |
| `OutOfMemoryError: Java heap space` | Gradle daemon | `org.gradle.jvmargs=-Xmx4g` in `android/gradle.properties` |
| `AGP 10+` rejected | too new for Flutter 3.50 | downgrade to 9.x |
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE`, `NO_MATCHING_ABIS` | signature/ABI mismatch | uninstall app; correct emulator ABI |
| 16 KB page-size warnings | native libs not aligned | update NDK (r28+), rebuild libs, update plugins (verify) |

## iOS / macOS

| Symptom | Fix |
|---|---|
| `CocoaPods could not find compatible versions` | `cd ios && pod repo update && pod install` (or `rm Podfile.lock Pods && pod install`); prefer SwiftPM for plugins that support it |
| `Module 'x' not found` | open `.xcworkspace`; `flutter clean`; `pod install` |
| Signing: `No profiles for 'x' were found` | team + automatic signing in Runner target, or match/profile path (see release skill) |
| `Undefined symbol` after adding plugin | min deployment target < plugin's; set platform in Podfile/target |
| Stale build | delete DerivedData (`~/Library/Developer/Xcode/DerivedData`) |
| Black screen at launch | UIScene lifecycle incomplete (3.50 requires it), `FlutterImplicitEngineDelegate` setup (verify against ios-latest guide) |
| `Swift Compiler Error: Sending ... risks causing data races` | Swift 6 strict concurrency in plugin/glue: annotate `@MainActor`/`Sendable`, or set language mode 5 for that target as a stopgap |
| Apple Silicon `arm64` simulator link errors | excluded archs in old Podfile | remove `EXCLUDED_ARCHS` hacks |

## Web/desktop

`flutter build web` fails with `dart:io` imports: guard with conditional imports (`if (dart.library.io)`). Linux needs `clang cmake ninja-build pkg-config libgtk-3-dev`; Windows needs Visual Studio "Desktop development with C++".

## CI-only failures

| Symptom | Cause | Fix |
|---|---|---|
| Works locally | different Flutter/JDK/Xcode | pin all three; print versions in CI |
| Gradle timeouts | no cache/daemon | cache `~/.gradle`; `--no-daemon` only if memory-limited |
| Keystore not found | secret not decoded | write from base64 secret to a temp file path in `key.properties` |
| Xcode image mismatch | runner image updated | pin image/Xcode explicitly |
| `flutter` not found for fastlane | PATH | export in step env |

## Dependency hygiene commands

```
flutter pub outdated                  # upgradable / resolvable / latest
flutter pub deps --style=compact
dart pub deps --json | jq ...         # find who pulls a package
flutter pub upgrade --major-versions  # then review the diff
dart pub unpack <pkg>                 # read a package source
```
Never `dependency_overrides` on release branches without an owner and a removal date.

## Checklist

- [ ] First error found, not the last
- [ ] Toolchain versions printed and compared with Flutter's minimums
- [ ] Fix verified with a clean build on CI, not just local
