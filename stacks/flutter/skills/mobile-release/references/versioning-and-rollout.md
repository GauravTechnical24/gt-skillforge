# Versioning, changelog and staged rollout

Read when: bumping versions, automating build numbers, planning phased/staged releases, hotfixes, rollback or forced updates.
Targets: Flutter 3.50 pubspec versioning, Play Console, App Store Connect. Verify store UI wording before acting.

## Version scheme

`pubspec.yaml`: `version: 1.4.2+27` → `versionName`/`CFBundleShortVersionString` = 1.4.2, `versionCode`/`CFBundleVersion` = 27.

| Rule | Detail |
|---|---|
| Semver for name | MAJOR breaking/redesign, MINOR features, PATCH fixes |
| Build number | strictly increasing integer per store; Play max 2,100,000,000; App Store: increasing per version (dot-separated ints allowed) |
| Source of truth | CI computes build number (`$GITHUB_RUN_NUMBER` + offset, or git commit count `git rev-list --count HEAD`), passes flags |
| Override at build | `flutter build appbundle --build-name=1.4.2 --build-number=$N` |
| Never | reuse a build number; edit pubspec by hand on release day without CI |

```bash
VERSION=$(grep '^version:' pubspec.yaml | sed 's/version: //; s/+.*//')
N=$(( $(git rev-list --count HEAD) + 1000 ))
flutter build appbundle --release --build-name="$VERSION" --build-number="$N" --obfuscate --split-debug-info=build/symbols/$VERSION+$N
```
Flavors with different applicationIds have independent Play listings and version counters.

## Branching

| Model | Use |
|---|---|
| Trunk + release tags | small teams: tag `v1.4.2`, build from tag |
| `release/1.4` branch | stabilise while main moves; cherry-pick fixes |
| Hotfix | branch from tag, fix, new patch version, expedited store review |
Tag only after the store accepted the build and with user approval. Keep the exact Flutter SDK version in `.fvmrc`/CI so any tag rebuilds identically.

## Changelog

Keep `CHANGELOG.md` (Keep a Changelog format). Generate store "What's new" from it (≤500 chars Play, ≤4000 App Store), per locale. Play: `fastlane/metadata/android/<locale>/changelogs/<versionCode>.txt`.

## Staged rollout

| Store | Mechanism |
|---|---|
| Play | production track rollout % (1 → 5 → 20 → 50 → 100); halt anytime; internal → closed → open testing first; `fastlane supply --rollout 0.05` |
| App Store | "Phased Release for Automatic Updates": 7-day ramp (1,2,5,10,20,50,100 %), pause up to 30 days; manual users can still update |
| TestFlight | internal (no review) → external groups (beta review) |
Gate each step on metrics for ≥24 h: crash-free users/sessions (≥99.5 % target), ANR rate, startup p90, key funnel conversion, support tickets. Define auto-halt thresholds before starting.

## Rollback

You cannot un-publish a delivered binary. Options:
1. **Halt rollout** (Play) / pause phased release (Apple).
2. **Server-side kill switch / feature flag** (Remote Config): disable broken feature without a release.
3. **Hotfix** with higher build number; request expedited review (Apple) / Play usually minutes-hours.
4. Play: you can re-promote a previous build only as a new release with a higher versionCode.
Design for it: feature flags for risky features, backward-compatible API versions, tolerant parsing, DB migrations forward-only with tested upgrade paths.

## Forced / recommended update

| Method | Notes |
|---|---|
| Android in-app updates (`in_app_update` plugin, verify) | flexible vs immediate flows, Play-installed only |
| iOS | check version via your backend or iTunes lookup, link to App Store; no OS API for force-update |
| Backend min-version header | API returns `426`/config `minSupportedVersion`; app shows blocking screen |
Keep a server-controlled `minSupportedVersion` from the first release: it is much harder to add later.

## Release train checklist (per release)

1. Freeze; changelog; version bump by CI.
2. Full `mobile-test` gate on release build; smoke on devices (clean install + upgrade from previous version, DB migration).
3. Upload symbols (Dart `--split-debug-info`, R8 mapping, dSYMs).
4. Internal/TestFlight → soak 1-2 days.
5. Store listing: screenshots, what's new, data safety/privacy answers current.
6. Staged rollout with monitoring dashboard open.
7. Tag, release notes, close milestone (with approval).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Play: `Version code X has already been used` | build number reused | CI counter; bump |
| App Store: `bundle version must be higher` | same | same |
| TestFlight build stuck "Processing"/missing compliance | export compliance flag | `ITSAppUsesNonExemptEncryption` in Info.plist |
| Upgrade crashes (fresh install fine) | DB/prefs migration | test upgrade path from N-1 and N-2 |
| Rollout stuck | review rejection | check Play "Publishing overview"/App Store Connect messages |

## Checklist

- [ ] Build number automated and monotonic
- [ ] Rollout stages + halt thresholds written down
- [ ] Kill switch and min-version mechanism exist
- [ ] Upgrade path tested from two previous versions
