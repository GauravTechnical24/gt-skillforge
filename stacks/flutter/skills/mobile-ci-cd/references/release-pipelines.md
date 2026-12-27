# Release pipelines: GitHub Actions and Codemagic

Read when: building a tag-triggered release workflow, adding approval gates, matrix builds, caching, Codemagic YAML, or release monitoring hooks.
Targets: GitHub Actions (`subosito/flutter-action`, `actions/*` majors: verify), Codemagic `codemagic.yaml` (verify keys against docs.codemagic.io), Flutter 3.50. Complements the setup skill's PR CI reference.

## Pipeline stages

```
tag v*  →  verify (analyze/test)  →  build android + ios (parallel)  →  upload to internal/TestFlight
        →  manual approval (environment)  →  promote staged rollout  →  monitor  →  tag release notes
```

## GitHub Actions: release workflow

```yaml
name: release
on:
  push: { tags: ['v*'] }
permissions: { contents: write }       # release notes only; keep minimal
concurrency: { group: release-${{ github.ref }}, cancel-in-progress: false }

jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4          # pin by SHA in production
      - uses: subosito/flutter-action@v2
        with: { flutter-version-file: pubspec.yaml, cache: true }
      - run: flutter pub get --enforce-lockfile
      - run: flutter analyze --fatal-infos && flutter test

  android:
    needs: verify
    runs-on: ubuntu-latest
    environment: android-release         # secrets scoped here; required reviewers optional
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: '17' }
      - uses: subosito/flutter-action@v2
        with: { flutter-version-file: pubspec.yaml, cache: true }
      - uses: ruby/setup-ruby@v1
        with: { bundler-cache: true, working-directory: android }
      - name: Signing files
        run: |
          echo "${{ secrets.UPLOAD_KEYSTORE_B64 }}" | base64 -d > android/upload-keystore.jks
          printf 'storeFile=%s\nstorePassword=%s\nkeyAlias=%s\nkeyPassword=%s\n' "$PWD/android/upload-keystore.jks" "${{ secrets.KEYSTORE_PASSWORD }}" "${{ secrets.KEY_ALIAS }}" "${{ secrets.KEY_PASSWORD }}" > android/key.properties
      - run: bundle exec fastlane android beta build:${{ github.run_number }}
        working-directory: android
        env: { PLAY_JSON_KEY: '${{ secrets.PLAY_JSON_KEY }}' }
      - uses: actions/upload-artifact@v4
        with: { name: android-release, path: |
                  build/app/outputs/bundle/prodRelease/*.aab
                  build/symbols
                  build/app/outputs/mapping/prodRelease/mapping.txt }
      - if: always()
        run: rm -f android/upload-keystore.jks android/key.properties

  ios:
    needs: verify
    runs-on: macos-latest                # pin image/Xcode (maxim-lobanov/setup-xcode)
    environment: ios-release
    steps:
      - uses: actions/checkout@v4
      - uses: subosito/flutter-action@v2
        with: { flutter-version-file: pubspec.yaml, cache: true }
      - uses: ruby/setup-ruby@v1
        with: { bundler-cache: true, working-directory: ios }
      - run: bundle exec fastlane ios beta build:${{ github.run_number }}
        working-directory: ios
        env: { ASC_KEY_ID: '${{ secrets.ASC_KEY_ID }}', ASC_ISSUER_ID: '${{ secrets.ASC_ISSUER_ID }}', ASC_KEY_P8_B64: '${{ secrets.ASC_KEY_P8_B64 }}', MATCH_PASSWORD: '${{ secrets.MATCH_PASSWORD }}' }
```
Promotion job: separate `workflow_dispatch` with an `environment: production` that requires reviewers and calls `fastlane android promote rollout:0.05`.
Secrets inside `run:` via `${{ }}` interpolation can leak into logs through injection: prefer `env:` variables and read `$VAR` in the script (shown above for fastlane; apply the same to signing steps in hardened repos).

## Caching and speed

| What | How |
|---|---|
| Flutter SDK + pub | `subosito/flutter-action` `cache: true` |
| Gradle | `actions/setup-java` with `cache: gradle` (verify) or `gradle/actions/setup-gradle` |
| SwiftPM/Pods | cache `ios/Pods` keyed by `Podfile.lock`; SwiftPM `~/Library/Caches/org.swift.swiftpm` |
| Android build | `--target-platform android-arm64` for tester builds only |
| macOS cost | build iOS only on tags/nightly; PR iOS check = `flutter build ios --no-codesign` weekly |

## Codemagic (`codemagic.yaml`)

```yaml
workflows:
  release:
    name: Release
    instance_type: mac_mini_m2          # verify current instance names
    max_build_duration: 60
    environment:
      flutter: stable                   # or pinned 3.50.x
      xcode: latest                     # pin when possible
      groups: [app_store_credentials, play_credentials, keystore]
      ios_signing: { distribution_type: app_store, bundle_identifier: com.example.app }
      android_signing: [upload_keystore]
    triggering:
      events: [tag]
      tag_patterns: [{ pattern: 'v*', include: true }]
    scripts:
      - flutter pub get && flutter analyze && flutter test
      - flutter build appbundle --release --build-number=$BUILD_NUMBER
      - xcode-project use-profiles && flutter build ipa --release --export-options-plist=/Users/builder/export_options.plist --build-number=$BUILD_NUMBER
    artifacts: [build/**/outputs/**/*.aab, build/ios/ipa/*.ipa, flutter_drive.log]
    publishing:
      app_store_connect: { auth: integration, submit_to_testflight: true }
      google_play: { credentials: $GCLOUD_SERVICE_ACCOUNT_CREDENTIALS, track: internal, submit_as_draft: true }
```
Codemagic manages iOS certificates/profiles via App Store Connect integration, so `match` is optional. Use `$BUILD_NUMBER` or `app-store-connect get-latest-testflight-build-number`/`google-play get-latest-build-number` CLI tools for continuity (verify names).

## Gates and policies

- Required checks on `main`: verify job; CODEOWNERS for `android/`, `ios/`, `.github/`.
- Release environment requires reviewer approval; only maintainers can create `v*` tags (tag protection rules).
- Dependabot for `pub`, `gradle`, `github-actions`, `bundler`.
- Fail release if `git status` dirty after codegen, or if debug flags/URLs are present (`grep -R "staging.example.com" build/` smoke).
- Post-build smoke: install AAB through bundletool on a device-farm device and launch (optional).

## Monitoring hooks

After upload, post a Slack/Teams message with version, build number, artifact links, and a link to the crash dashboard filtered to the new release. Scheduled workflow (hourly for 48 h) can query the crash API (Sentry/Crashlytics BigQuery) and open an issue when crash-free users drops below the threshold (verify API).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Tag build uses wrong version | version from pubspec not tag | assert `v$VERSION` equals pubspec version |
| iOS job hangs on keychain prompt | not CI keychain | `setup_ci` or Codemagic signing |
| Secrets empty on PRs from forks | by design | no release/signing in PR workflows |
| macOS minutes burn | PR runs on macOS | restrict to tags |
| Parallel releases collide on build number | two runs | `concurrency` group; one counter source |
| Artifacts missing symbols | path wrong | list `build/symbols` explicitly |

## Checklist

- [ ] Tag-triggered, approval-gated, least-privilege workflow
- [ ] Android/iOS built in parallel; symbols and mapping archived
- [ ] No secrets in logs or artifacts; temp signing files removed
- [ ] Notification + monitoring link after upload
