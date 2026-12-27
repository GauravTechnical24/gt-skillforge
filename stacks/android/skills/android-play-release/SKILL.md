---
name: android-play-release
description: Use to ship an Android app: Play Console tracks and staged rollouts, app bundles, Play App Signing, CI/CD with GitHub Actions or Fastlane, release checks, policy declarations, vitals monitoring.
---

# Android Play release and CI/CD

## Quick rules
- Ship **AAB** (`bundleRelease`), signed with an upload key; enrol in Play App Signing. Never commit keystores; CI reads them from secrets.
- `versionCode` monotonic and automated (CI run number or `git rev-list --count`); `versionName` semver from a tag.
- Release path: internal testing (immediate) -> closed testing -> open (optional) -> production **staged rollout** (1% -> 5% -> 20% -> 50% -> 100%). Halt on regressions; fixes ship as a new versionCode.
- New personal developer accounts need closed testing with a minimum tester count/duration before production (verify current rule in Play Console help).
- Gate each stage on vitals: crash-free users, ANR rate, startup, plus your own analytics; compare against the previous version.
- `targetSdk` must meet the Play deadline (36 since 2026-08-31 for new apps/updates; 37 by Aug 2027; verify), plus 16 KB page-size compatibility for native code.
- Declarations before submit: data safety form, content rating, ads, target audience, app access (test credentials for reviewers), foreground service types, permissions (SMS, location, photo/video), account deletion URL.
- Pre-launch report (Play) and your own release smoke test run on a release-signed build, R8 on.
- Upload mapping files and native symbols (included in AAB; also to Crashlytics/Sentry if used).
- CI pipeline order: lint -> unit tests -> assembleDebug -> instrumented tests (managed device) -> bundleRelease -> sign -> upload to internal track. Promotion to production is a manual approval step.
- Never publish, promote or increase rollout without explicit user approval; prepare artifacts and ask.
- Keep a `CHANGELOG`, release notes per locale (`<en-US>` text blocks, 500 chars), and tag `vX.Y.Z` on the exact commit shipped.
- In-app updates (`AppUpdateManager`): flexible for normal, immediate only for critical fixes; remote force-update flag as fallback.
- Review prompts: In-App Review API, after a success moment, never on a button.
- Rollback = halt rollout + ship higher versionCode with reverted change; Play cannot downgrade installs.

## Decision table
| Need | Choice |
|---|---|
| Simple pipeline, GitHub | GitHub Actions + Gradle Play Publisher or r0adkll/upload-google-play |
| Multi-platform lanes, screenshots | Fastlane `supply` |
| Many modules, slow CI | Gradle remote build cache, `--configuration-cache`, split jobs |

## References
| File | Read when |
|---|---|
| `references/play-release-checklist.md` | tracks, rollout, declarations, store listing, vitals, post-release monitoring |
| `references/ci-github-actions-fastlane.md` | writing CI workflows, signing in CI, Play upload, Fastlane, versioning automation |
