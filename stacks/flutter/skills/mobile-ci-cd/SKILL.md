---
name: mobile-ci-cd
description: Use for Flutter flavors/environments, release pipelines on GitHub Actions, Codemagic or fastlane, signing secrets, build numbers and automated store uploads.
---

# Mobile CI/CD and environments

PR checks (format, analyze, test) live in the setup skill's CI reference. This skill covers environments and release pipelines.

## Quick rules

- Environments = flavors (Android `productFlavors`, iOS schemes + xcconfig) × Dart entrypoint/`--dart-define-from-file`. One applicationId/bundle id per environment so dev, staging and prod install side by side.
- Config files `env/{dev,staging,prod}.json` hold non-secret values only. Secrets never ship in the app; CI secrets only sign and upload.
- Pin Flutter (`.fvmrc` or `flutter-version-file`), JDK 17, Xcode, Ruby/fastlane (Gemfile + lock). Print versions in the job.
- Build number comes from CI (monotonic), version name from pubspec/tag. Never reuse.
- Release builds only from tags or protected branches; PR builds are debug or unsigned.
- Signing material: base64 secrets → temp files/keychain, deleted after job. Prefer App Store Connect API key and Play service account over passwords.
- Android: AAB + upload key; iOS: `match`/managed signing, `build ipa`. Upload symbols (Dart split-debug-info, R8 mapping, dSYM) in the same job.
- Store upload jobs need a manual approval gate (GitHub Environments with required reviewers, Codemagic manual publish). Never auto-submit for review or 100 % rollout.
- Cache pub, Gradle, SwiftPM/Pods; cancel superseded runs; set timeouts.
- Treat third-party actions as supply-chain: pin by SHA, least `permissions:`, no secrets to forks (`pull_request_target` with care).
- Artifacts: AAB/IPA, symbols, mapping, coverage, test reports; retain 30-90 days.
- Reproduce locally: every CI step is a script/lane (`make release-android` or `fastlane android_beta`), not YAML-only logic.

## Choose a runner

| Option | Fit |
|---|---|
| GitHub Actions + fastlane | already on GitHub, full control; macOS minutes cost 10x Linux |
| Codemagic | Flutter-first, managed iOS signing, built-in store publishing, M-series macOS |
| Xcode Cloud / Play-only tools | iOS-only builds tied to App Store Connect |
| Bitrise / CircleCI / GitLab | existing org standard |

## References

| File | Read when |
|---|---|
| `references/flavors-environments.md` | setting up dev/staging/prod flavors on Android, iOS, Dart; icons, names, Firebase per flavor |
| `references/fastlane-signing.md` | fastlane lanes, match, Play/TestFlight upload, keystore and secrets handling |
| `references/release-pipelines.md` | GitHub Actions and Codemagic release workflows, gates, caching, versioning, monitoring |
