---
name: mobile-release
description: Use before shipping to Play Store or App Store: version, signing, store requirements, CI, staged rollout, monitoring, rollback plan.
---

# Release Engineering

Never submit, upload, tag or publish without explicit user approval. Prepare, then ask.

## Pre-release gate

1. Clean tree on the release branch; changelog; version bump (`pubspec.yaml` `version: x.y.z+build`, strictly increasing build number).
2. `mobile-test` full gate green on release build; smoke-test the release artifact (not debug) on real devices.
3. `mobile-security` pre-release review; no debug flags, test endpoints, or verbose logging.
4. Dependencies and toolchain match `references/store-requirements.md`.

## Android

- App Bundle (`flutter build appbundle --release`), Play App Signing, keystore never in repo.
- **targetSdk:** Play required API 36 from Aug 31, 2026; Android's blog says API 37 will be required by Aug 2027. Check Play Console policy for the current date.
- Data safety form, permissions declarations, foreground service types, 16 KB page-size compatibility for native libs.
- Use R8/minify with tested keep rules; upload mapping and native debug symbols.
- Roll out: internal → closed → staged production (1-5-20-50-100%) and watch crash rate.

## iOS

- Built with the Xcode/SDK required by App Store Connect now (Xcode 26 / iOS 26 SDK); the iOS 27 SDK requirement was announced for April 2027, so confirm the exact date in App Store Connect news.
- UIScene lifecycle adopted; privacy manifest and required-reason APIs; usage strings; export compliance; Sign in with Apple if other social logins; account deletion in-app if accounts exist.
- Archive → TestFlight → phased release.
- Upload dSYMs to the crash reporter.

## CI/CD

Pinned Flutter/JDK/Xcode versions; cache pub/Gradle; secrets from the CI secret store; signing via fastlane or equivalent; artifacts retained; build number from CI.

## After release

Monitor crash-free rate, ANRs, startup, key funnels for 24-72 h; rollback plan = halt rollout, hotfix branch, expedited review. Update `CHANGELOG` and tag only with approval.

## Output

Checklist with ✔/✘, blockers, exact commands run, store items needing a human (console forms, screenshots, review notes). 
## References

| File | Read when |
|---|---|
| `references/store-requirements.md` | dated store/toolchain requirements and sources |
| `references/versioning-and-rollout.md` | version/build numbers, branching, staged rollout, rollback, forced update |
| `references/play-store-release.md` | Play signing, AAB, console forms, supply automation, policy |
| `references/app-store-release.md` | iOS signing, TestFlight, App Store Connect, review guidelines, fastlane |
