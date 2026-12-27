# Play Console release checklist and monitoring

Read when: preparing a first release or update, handling Play policy declarations, planning rollout and post-release monitoring. Policy details change: confirm in Play Console Help (verify items marked).

## Release flow
| Stage | Purpose | Gate to next |
|---|---|---|
| Internal testing (<=100 testers) | smoke test the real Play-signed build, same-day | install via Play link works, login/purchase flows OK |
| Closed testing | QA/beta group; required before prod for new personal accounts (verify count/days) | no P0/P1 bugs, pre-launch report clean |
| Open testing | optional public beta | crash-free rate >= prod baseline |
| Production staged rollout | 1 -> 5 -> 20 -> 50 -> 100% over days | vitals within thresholds at each step |
Halt rollout in Console if crash/ANR spikes. Managed publishing lets you hold approved changes until you press publish.

## Before upload
- [ ] `./gradlew :app:bundleRelease` from a clean checkout in CI, signed with upload key
- [ ] targetSdk meets current policy (36 now; plan 37) and compileSdk >= targetSdk
- [ ] Native libs 16 KB-aligned (verify with APK Analyzer or `check_elf_alignment.sh`)
- [ ] Release build smoke-tested on min-SDK and latest device, plus a tablet/foldable emulator
- [ ] R8 mapping + native debug symbols present in the bundle
- [ ] Crash reporter initialised in release with symbol upload
- [ ] No debug endpoints/logging; `debuggable=false`
- [ ] Permissions minimal; runtime flows tested for denial
- [ ] Deep links verified (`pm get-app-links`)
- [ ] Locale resources complete; screenshots for phone, 7"/10" tablet, foldable, Wear/TV as applicable

## Console declarations (App content)
| Item | Notes |
|---|---|
| Data safety | match SDK behavior; update with every SDK change; mismatches cause rejections |
| Privacy policy URL | required if personal data / sensitive permissions |
| Content rating (IARC questionnaire) | redo after adding UGC/gambling/etc. |
| Ads declaration | contains ads yes/no |
| Target audience / Families | children apps need Families policy + certified SDKs |
| App access | give reviewers working credentials/instructions if login-gated |
| Foreground service declaration | type per service + justification (and video for some, verify) |
| Permissions declaration | SMS/call log, background location, MANAGE_EXTERNAL_STORAGE, QUERY_ALL_PACKAGES, exact alarms, health: need approval |
| Financial features, health apps, government apps | additional forms |
| Account deletion | in-app deletion path + web URL |
| Advertising ID | declare usage; `AD_ID` permission removed if unused |
Photo/video access: use Photo Picker; broad `READ_MEDIA_*` needs a declaration and is rejected unless core.

## Store listing
Title (30), short description (80), full (4000), 2-8 phone screenshots (16:9 or 9:16, min 320px), 1024x500 feature graphic, 512px icon. Localize at least top markets. Experiments: store listing experiments for A/B tests. Custom listings for campaigns.

## In-app updates and reviews
```kotlin
val mgr = AppUpdateManagerFactory.create(ctx)
mgr.appUpdateInfo.addOnSuccessListener { info ->
    if (info.updateAvailability() == UpdateAvailability.UPDATE_AVAILABLE && info.isUpdateTypeAllowed(AppUpdateType.FLEXIBLE))
        mgr.startUpdateFlowForResult(info, launcher, AppUpdateOptions.newBuilder(AppUpdateType.FLEXIBLE).build())
}
```
Use `ReviewManager` (In-App Review) after positive events; quota-limited, no result signal. Prefer a server-driven min-supported-version check for forced upgrades (API returns 426 + store link).

## Monitoring after release
| Signal | Where | Action threshold (starting point) |
|---|---|---|
| Crash rate / ANR rate | Play vitals, Crashlytics/Sentry | user-perceived crash > 1.09%, ANR > 0.47% hurts visibility (verify); halt if 2x baseline |
| Startup, slow frames, wakeups | Android vitals | regress >10% vs previous |
| Reviews/support tickets | Console reviews | triage within 48 h |
| Business funnels | analytics | drop > X% in login/checkout |
| Install/uninstall | Console | uninstall spike on new version |
Daily check for 3 days, then weekly. Hotfix procedure: branch from tag, fix, bump versionCode, internal -> staged rollout 20% (skip middle steps if critical).

## Device catalog and compatibility
Play device catalog excludes devices by hardware/OS; check exclusions after adding `uses-feature` (camera, bluetooth: set `android:required="false"` where optional). Large-screen quality: Play shows tablet/foldable ratings; follow large-screen app quality guidelines.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| "Version code already used" | not incremented | CI-driven versionCode |
| Upload rejected: signed with wrong key | not upload key | use configured upload key; reset via Console |
| Rejected: data safety mismatch | SDK collects undisclosed data | audit SDKs, update form |
| Rejected: FGS/permission declaration | missing or unjustified | complete declaration; choose narrower API |
| Crashes only from Play installs | Play-signed/R8/split differences | test via internal track, not sideload |
| Devices lost after update | new `uses-feature required` | mark optional |
| "App not available" in country | availability not set | set countries in Console |

## Checklist
- [ ] Declarations done; pre-launch report reviewed
- [ ] Staged rollout plan with owners and halt criteria
- [ ] Mapping/symbols uploaded; crash tool receives events from release build
- [ ] Tag + release notes archived
