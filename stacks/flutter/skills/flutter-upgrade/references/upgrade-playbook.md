# Flutter upgrade playbook

Read when: moving a project to a newer Flutter/Dart stable, recovering from a failed upgrade, or setting up SDK pinning.
Targets: Flutter 3.50 / Dart 3.14 as latest (2026-11), release cadence roughly quarterly in 2026 (3.41 Feb, 3.44 May, 3.47 Aug, 3.50 Nov per this repo's version reference). Source: docs.flutter.dev/release/upgrade, /release/breaking-changes (verify).

## 0. Prepare

| Step | Command / action |
|---|---|
| Clean baseline | `git status` clean; CI green on main |
| Record state | `flutter --version -v`, `dart --version`, `flutter doctor -v`, `flutter pub outdated > outdated.txt`, size/startup baseline (`--analyze-size`) |
| Tag | `git tag pre-upgrade-<date>`; branch `chore/flutter-<ver>` |
| Read | release notes + breaking changes for each version; list items touching your code (`grep` for APIs) |
| Pin tool | `.fvmrc` (`fvm use 3.50.1`) or CI `flutter-version-file`; `fvm flutter` in scripts/IDE (`.vscode/settings.json` `dart.flutterSdkPath`) |

## 1. SDK

```bash
fvm install 3.50.1 && fvm use 3.50.1      # or: flutter upgrade / flutter downgrade <ver>
flutter pub get
flutter analyze > analyze-before.txt
dart fix --dry-run
dart fix --apply
dart format .
```
Update `environment:` constraints only when you need new language/API (`sdk: ^3.14.0`, `flutter: ">=3.50.0"`). Libraries keep lower bounds.

## 2. Dependencies

```bash
flutter pub upgrade --major-versions <group of packages>
flutter pub outdated --no-dev-dependencies
```
Group: (a) analyzer-bound generators, (b) state/routing, (c) networking/data, (d) Firebase as a set (`flutterfire` BOM-like alignment: all `firebase_*` latest together), (e) UI kits, (f) platform plugins (permissions, camera, maps). After each group: pub get, build_runner, analyze, tests. See `dependency-hygiene.md` for the details.

## 3. Platform toolchains

| Platform | Steps |
|---|---|
| Android | open `android/` and compare against a fresh `flutter create` in a temp dir: `settings.gradle(.kts)`, wrapper, `build.gradle(.kts)`, manifest; update AGP/Gradle/KGP/JDK to Flutter's minimums; `./gradlew :app:assembleRelease`; fix plugin DSL breakages |
| iOS/macOS | compare `ios/` with a fresh template (AppDelegate/SceneDelegate, Info.plist scene manifest, Podfile platform, xcconfig); `cd ios && pod repo update && pod install` or SwiftPM; Xcode build both Debug and Release; archive test |
| Web | `flutter build web --release` (+ `--wasm`), check `web/index.html` against template, bootstrap changes |
| Windows/Linux | rebuild runner folders if template changed (`flutter create --platforms=... .` in a temp dir and diff) |
Diffing against a fresh `flutter create` project is the fastest way to find required native changes. Commit native template alignments in their own commit.

## 4. Verify

| Area | Check |
|---|---|
| Static | `flutter analyze --fatal-infos`; zero new `deprecated_member_use` (or tracked) |
| Unit/widget | full suite; fix flakes exposed by timing/engine changes |
| Golden | regenerate on CI OS; review diffs (fonts, text metrics, shadows) |
| Integration | critical journeys on one low-end Android, one current Android, one iOS device |
| Builds | debug + release (obfuscated) for each platform; `bundletool` install test; `xcodebuild archive` |
| Runtime | launch, login, deep link, push, camera/permissions, purchase sandbox, background task, rotation/foldable, a11y 200 % text |
| Perf | cold start, scroll frame times, memory, app size vs baseline |
| Upgrade path | install previous production build → upgrade in place → data migrates |
| CI | cache keys include SDK version; matrix passes |

## 5. Ship

Release candidate → internal track/TestFlight → soak → staged rollout with monitoring (see release skill). Keep the upgrade branch separate from feature work or freeze features during the upgrade week.

## Rollback

1. Revert SDK pin (`fvm use <old>`), restore `pubspec.lock` from tag, `flutter clean && flutter pub get`.
2. Native folders: `git checkout pre-upgrade-<date> -- android ios macos`.
3. If already released: halt rollout, hotfix with the old toolchain from the tag (CI image must still be available: keep pinned versions and cache), or fix forward if small.

## Fixing a failed upgrade systematically

| Symptom | Next step |
|---|---|
| Hundreds of analyzer errors | fix the first file's errors, rerun; many cascade from one package/API |
| `pub get` conflicts | `dart pub deps`, upgrade the blocking package, check its changelog for SDK constraints |
| Gradle/Xcode failures | compare with fresh template; build-failure playbook in the debug skill |
| Tests fail only after upgrade | bisect by reverting dependency groups; check fake-async/engine behavior changes |
| Runtime behavior change | search release notes for "behavior change"; use `flutter run -v`, DevTools |

## Cadence and process

- Calendar one upgrade per quarter (soon after each stable) so jumps stay small; assign an owner.
- Subscribe: flutter/flutter releases, flutter-announce, dart-lang/sdk CHANGELOG, Android/Apple developer news.
- Keep an `UPGRADING.md` log: date, versions, issues, fixes: speeds the next one.
- Beta/main channel builds in a scheduled CI job (allow failure) to detect breakage early.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| IDE uses another SDK than CLI | SDK path not pinned | set `dart.flutterSdkPath`, restart analysis |
| CI passes, local fails (or inverse) | different SDK/caches | print versions, pin both |
| `flutter downgrade` wipes engine cache slowly | expected | use FVM versions side by side |
| Upgraded SDK but Gradle still old | wrapper not updated | edit `gradle-wrapper.properties` |
| Store rejects after upgrade | privacy manifest/SDK requirement changed | check store requirements file |

## Checklist

- [ ] Baseline recorded, tag created, SDK pinned everywhere
- [ ] `dart fix`, dependency groups, native templates aligned in separate commits
- [ ] Full verification matrix on devices, upgrade-in-place tested
- [ ] Rollback path and monitoring plan ready before release
