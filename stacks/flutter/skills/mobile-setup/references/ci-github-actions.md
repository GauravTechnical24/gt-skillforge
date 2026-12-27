# CI for Flutter with GitHub Actions

Read when: adding or fixing CI: format/analyze/test, builds, caching, version pinning, coverage, and signing hand-off to release tooling.
Targets: GitHub Actions, `subosito/flutter-action` (verify current major), Flutter 3.50 stable, JDK 17, macOS runners with Xcode 27 (verify image labels). Store release automation is covered by the release skill; this file stops at signed-artifact production hooks.

## Pin everything

| Item | How |
|---|---|
| Flutter | `flutter-version: 3.50.x` or `flutter-version-file: pubspec.yaml`/`.fvmrc`; channel stable |
| JDK | `actions/setup-java` temurin 17 |
| Xcode | `maxim-lobanov/setup-xcode` or `sudo xcode-select`; verify image has Xcode 27 |
| Actions | pin by commit SHA or major; Dependabot for `github-actions` |
| Packages | commit `pubspec.lock` (apps); `flutter pub get --enforce-lockfile` (verify flag availability) |

## Core workflow

```yaml
name: ci
on:
  pull_request:
  push: { branches: [main] }
concurrency: { group: ci-${{ github.ref }}, cancel-in-progress: true }
permissions: { contents: read }

jobs:
  check:
    runs-on: ubuntu-latest
    timeout-minutes: 25
    steps:
      - uses: actions/checkout@v4
      - uses: subosito/flutter-action@v2
        with: { channel: stable, flutter-version: 3.50.x, cache: true }
      - run: flutter --version
      - run: flutter pub get
      - run: dart run build_runner build --delete-conflicting-outputs
      - run: dart format --output=none --set-exit-if-changed .
      - run: flutter analyze --fatal-infos
      - run: flutter test --coverage --reporter=github
      - run: git diff --exit-code              # stale generated files / l10n
      - uses: actions/upload-artifact@v4
        if: always()
        with: { name: coverage, path: coverage/lcov.info }

  build-android:
    needs: check
    runs-on: ubuntu-latest
    timeout-minutes: 40
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: '17' }
      - uses: subosito/flutter-action@v2
        with: { channel: stable, flutter-version: 3.50.x, cache: true }
      - uses: gradle/actions/setup-gradle@v4
      - run: flutter pub get
      - run: flutter build apk --debug --dart-define-from-file=config/ci.json
      # release: flutter build appbundle --release --obfuscate --split-debug-info=build/symbols  (signing via secrets, see release skill)

  build-ios:
    needs: check
    runs-on: macos-15            # use the image with Xcode 27 when available (verify)
    timeout-minutes: 45
    steps:
      - uses: actions/checkout@v4
      - uses: subosito/flutter-action@v2
        with: { channel: stable, flutter-version: 3.50.x, cache: true }
      - run: flutter pub get
      - run: flutter build ios --debug --no-codesign --dart-define-from-file=config/ci.json
```
Run `build-ios` on PRs touching `ios/`, `pubspec.*`, or nightly to save macOS minutes (`paths:` filters / `dorny/paths-filter`).

## Caching

| Cache | Notes |
|---|---|
| Flutter SDK + pub | `cache: true` in flutter-action |
| Gradle | `gradle/actions/setup-gradle` |
| CocoaPods/SPM | cache `ios/Pods` keyed by `Podfile.lock`; SwiftPM `~/Library/Caches/org.swift.swiftpm` |
| build_runner | skip; generation is fast enough, or cache `.dart_tool/build` keyed by hash of sources (risky) |

## Test matrix and quality gates

- Unit/widget tests on Linux. Goldens: generate/compare on one OS only (font rendering differs).
- Integration tests: Android emulator via `reactivecircus/android-emulator-runner` (KVM on Linux) or device farm (Firebase Test Lab, BrowserStack) for real devices and foldables; iOS simulator on macOS.
- Coverage gate: parse `lcov.info`, fail under threshold (e.g. 60% on domain/data), exclude generated files via `lcov --remove`.
- Dependency audit: `flutter pub outdated` (informational), `dart pub deps` license check script; secret scanning (gitleaks) on PRs.
- Size budget: `flutter build apk --analyze-size` upload JSON; compare in release job.

## Secrets and signing in CI

Store keystore (base64) and passwords in GitHub Actions secrets/environments with required reviewers for production; write `key.properties` at job time; delete after. iOS: App Store Connect API key + fastlane match/`xcodebuild` with a distribution cert in a temp keychain, or Codemagic/Xcode Cloud. Never print secrets; restrict `pull_request` from forks (no secrets). Use environment protection rules for release jobs. Details: release skill.

## Monorepo/workspace

`dart pub workspaces`: one `flutter pub get` at root; run `flutter test` per package via `melos exec`/`melos run test` with `--since` for affected packages (verify tool).

## Versioning

Derive build number from `github.run_number` or tags: `flutter build appbundle --build-number=$GITHUB_RUN_NUMBER --build-name=1.4.0`; never edit pubspec in CI commits without a bot policy.

## Alternatives

| Service | Pros |
|---|---|
| Codemagic | Flutter-first, macOS builders, signing built-in |
| Xcode Cloud | tight Apple integration |
| Bitrise / CircleCI | flexible pipelines |
Keep pipeline steps as scripts in `tool/ci/*.sh` so providers are swappable.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| "Flutter version mismatch" locally vs CI | unpinned | pin in CI and `.fvmrc` |
| Analyze passes locally, fails in CI | generated files missing/stale | run build_runner in CI, `git diff --exit-code` |
| Golden diffs only on CI | OS/fonts | goldens on a single OS, load fonts |
| macOS minutes explode | iOS build on every push | path filters, nightly |
| Gradle OOM | default heap | `org.gradle.jvmargs=-Xmx4g` in `gradle.properties` |
| Secrets leak in forks | `pull_request_target` misuse | avoid; separate trusted workflow |
| Flaky emulator tests | cold boot/timeouts | `emulator-boot-timeout`, retries, `--no-window` snapshots |

## Checklist

- [ ] Flutter/JDK/Xcode pinned; lockfile committed
- [ ] format, analyze (`--fatal-infos`), test, generated-diff gates on every PR
- [ ] Android and iOS debug builds in CI (iOS path-filtered)
- [ ] Concurrency cancel, timeouts, least-privilege permissions
- [ ] Secrets only in protected environments
