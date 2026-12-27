# Audit commands for a Flutter repo (read-only)

Read when: running the discover pass and you need exact commands and greps to gather facts quickly and cheaply.
Targets: POSIX shell (macOS/Linux), ripgrep optional (`rg`), Flutter 3.50 / Dart 3.14 project. Every command below is read-only except the explicit "runs build" group; run those only when allowed.

## 1. Orientation

```
git status --short | head -20 ; git log --oneline -10 ; git branch --show-current
ls ; cat README.md | head -60
cat pubspec.yaml ; ls pubspec.lock .fvmrc .tool-versions 2>/dev/null
cat analysis_options.yaml 2>/dev/null
ls .github/workflows .gitlab-ci.yml codemagic.yaml bitrise.yml fastlane 2>/dev/null
```
Workspace repo? look for `workspace:` in root pubspec, `melos.yaml`, `apps/`, `packages/`.

## 2. Versions

```
flutter --version ; dart --version ; flutter doctor -v 2>&1 | head -60
grep -nE "sdk:|flutter:" pubspec.yaml | head
grep -nE "distributionUrl" android/gradle/wrapper/gradle-wrapper.properties
grep -rnE "com.android.application|org.jetbrains.kotlin.android|agp" android/settings.gradle* android/build.gradle* android/app/build.gradle* 2>/dev/null | head
grep -nE "compileSdk|targetSdk|minSdk|namespace|applicationId" android/app/build.gradle* | head
grep -nE "IPHONEOS_DEPLOYMENT_TARGET|PRODUCT_BUNDLE_IDENTIFIER|SWIFT_VERSION" ios/Runner.xcodeproj/project.pbxproj | sort -u | head
ls ios/Flutter ios/Runner/*.swift ; grep -c "UIApplicationSceneManifest" ios/Runner/Info.plist
```

## 3. Structure and size

```
find lib -maxdepth 2 -type d | sort
find lib -name '*.dart' | wc -l ; find test -name '*_test.dart' | wc -l
find lib -name '*.dart' ! -name '*.g.dart' ! -name '*.freezed.dart' -exec wc -l {} + | sort -rn | head -15     # largest files
grep -rln "extends StatefulWidget" lib | wc -l ; grep -rln "ConsumerWidget\|ConsumerStatefulWidget" lib | wc -l
ls lib/features lib/src/features 2>/dev/null
```

## 4. Architecture signals

```
grep -rnE "package:dio|package:http/" lib --include=*.dart | grep -v "/data/\|/core/" | head        # networking outside data layer
grep -rnE "Dio\(|http\.Client\(" lib | head                                                          # clients created ad hoc
grep -rnE "GetIt|get_it|Get\.(to|put|find)" lib | head                                               # service locators / GetX
grep -rnE "setState\(" lib | wc -l ; grep -rnE "StateProvider|StateNotifierProvider|ChangeNotifierProvider" lib | wc -l
grep -rnE "BuildContext" lib --include=*_repository*.dart --include=*_service*.dart | head           # context in data layer
grep -rnE "import 'package:flutter" lib/features/*/domain 2>/dev/null | head
```

## 5. State, routing, data, auth packages

```
grep -nE "riverpod|bloc|provider|get:|mobx|signals" pubspec.yaml
grep -nE "go_router|auto_route|beamer|fluro" pubspec.yaml
grep -nE "dio|retrofit|http:|chopper|graphql|serverpod|supabase|firebase" pubspec.yaml
grep -nE "drift|sqflite|isar|hive|objectbox|shared_preferences|secure_storage" pubspec.yaml
grep -nE "freezed|json_serializable|build_runner|riverpod_generator" pubspec.yaml
```

## 6. Risk scan (security and platform)

```
grep -rnE "(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}" lib android ios --include=*.dart --include=*.kt --include=*.xml --include=*.plist | head   # hard-coded secrets (review hits manually)
git ls-files | grep -E "\.env|google-services\.json|GoogleService-Info\.plist|key\.properties|\.jks|\.keystore|\.p12" 
grep -rnE "http://" lib android/app/src ios/Runner --include=*.dart --include=*.xml --include=*.plist | grep -v "localhost\|10.0.2.2\|schemas\|w3.org\|apple.com\|android.com" | head
grep -rn "usesCleartextTraffic\|NSAllowsArbitraryLoads" android ios | head
grep -n "android:exported\|android:allowBackup\|debuggable" android/app/src/main/AndroidManifest.xml
grep -rnE "setPreferredOrientations|screenOrientation|resizeableActivity" lib android/app/src/main | head          # orientation locks
grep -rnE "print\(|debugPrint\(" lib | wc -l
grep -rnE "WillPopScope|MaterialStateProperty|withOpacity\(|\.background\b" lib | wc -l                           # deprecated APIs
grep -rnE "package:flutter/(material|cupertino)\.dart" lib | wc -l                                               # 3.50 migration surface
grep -rnE "Text\('[A-Za-z]" lib/features | wc -l                                                                # hard-coded strings
grep -rnE "Color\(0x|fontSize:" lib/features | wc -l                                                            # hard-coded styling
```

## 7. Dependencies health

```
flutter pub outdated 2>&1 | head -60
flutter pub deps --style=compact | head -80
dart pub deps --json | jq '.packages | length'            # if jq available
```
For each risky package: last publish date, publisher, SDK constraint, AGP 9 / SwiftPM support (check changelog/issues). Flag packages with no release for 12+ months.

## 8. Tests and quality (runs analyzer/tests: allowed if user permits)

```
flutter analyze 2>&1 | tail -30
flutter test --coverage 2>&1 | tail -30            # then: lcov summary if available
dart format --output=none --set-exit-if-changed . ; echo $?
```
Record: analyzer counts by severity, failing tests, coverage % (if any), test/lib file ratio, golden/integration presence.

## 9. Build smoke (runs build: ask first)

```
flutter build apk --debug 2>&1 | tail -30
flutter build ios --debug --no-codesign 2>&1 | tail -30      # macOS only
```

## 10. Output hygiene

Quote file:line for each finding (`grep -n`, not guesses). Separate **verified** (command output) from **assumed**. Keep the final map under ~60 lines; put raw outputs nowhere permanent.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Grep misses code | generated/other source roots | include `packages/`, `apps/` |
| False secret hits | test fixtures, placeholders | confirm before reporting |
| Doctor output huge | verbose | `head`, only red/yellow items |
| Command modifies files | `pub get`, `build` side effects | note them; they change lockfile/`build/` |
| Long outputs burn context | no filtering | `| head`, `| tail`, `wc -l` |

## Checklist

- [ ] Versions, structure, state/routing/data choices recorded
- [ ] Risk greps run; hits triaged
- [ ] Outdated/abandoned packages listed
- [ ] Analyze/test baseline captured (or marked not run)
- [ ] Findings include file:line and severity
