# Apple App Store release procedure

Read when: first iOS submission, certificates/profiles, TestFlight, App Store Connect metadata, privacy manifests, review rejections, or automation with fastlane/ASC API.
Targets: Flutter 3.50, Xcode per current App Store Connect requirement (see `store-requirements.md` for dates), iOS min 15. Verify Apple UI/policy before acting.

## One-time setup

1. Apple Developer Program membership; App ID (bundle id, per flavor); capabilities (Push, Sign in with Apple, Associated Domains) enabled.
2. App Store Connect app record: name, SKU, primary language, bundle id.
3. Signing: prefer **automatic signing** locally; in CI use an **App Store Connect API key** (`.p8`, key id, issuer id) + `fastlane match` (certs/profiles in a private encrypted git repo or S3) or Xcode Cloud/Codemagic managed signing.
4. Xcode: Runner target → Signing & Capabilities → team; Release config uses distribution profile; bundle id per flavor/scheme.

## Build and upload

```bash
flutter build ipa --release --flavor prod -t lib/main_prod.dart \
  --dart-define-from-file=env/prod.json --obfuscate --split-debug-info=build/symbols/$VER \
  --export-options-plist=ios/ExportOptions.plist
# output build/ios/ipa/*.ipa   →   upload:
xcrun altool --upload-app -f build/ios/ipa/App.ipa -t ios --apiKey $KEY_ID --apiIssuer $ISSUER   # or Transporter app, or fastlane pilot/deliver
```
(altool is deprecated in favour of `xcrun notarytool`/Transporter/`asc` flows for some tasks: prefer fastlane `upload_to_testflight`; verify.)
`ExportOptions.plist`: `method` = `app-store-connect` (verify key value; older `app-store`), `teamID`, `signingStyle`, `provisioningProfiles` map.
dSYMs: from the archive (`build/ios/archive/Runner.xcarchive/dSYMs`) to the crash tool.

## TestFlight

Internal testers (≤100 App Store Connect users, no review) get builds in minutes; external groups need Beta App Review per new version. Provide test account in "App Review Information". Set `ITSAppUsesNonExemptEncryption` (usually `false` if only HTTPS) to skip the export compliance prompt.

## App Store Connect metadata

| Item | Notes |
|---|---|
| Screenshots | required sizes per device family (6.9"/6.5" iPhone, 13"/12.9" iPad if supported); avoid showing unreleased features |
| Description, keywords (100 chars), support URL, marketing URL | localise |
| **App Privacy** (nutrition label) | collected data types per SDK; must match privacy manifests |
| Age rating questionnaire | updated 2025-26 categories (verify) |
| Review notes | demo credentials, how to reach gated features, hardware requirements |
| Version release | manual / automatic / scheduled; phased release toggle |

## Review guidelines to pre-check

| Guideline | Typical Flutter pitfall |
|---|---|
| 2.1 completeness | placeholder content, crashes, broken links, demo account missing |
| 2.5.1 public APIs only | calling private/undocumented APIs, or APIs without usage reason |
| 3.1.1 in-app purchase | digital goods must use IAP (see current exceptions by region: verify) |
| 4.8 login services | offering third-party social login ⇒ also an equivalent privacy-preserving option (Sign in with Apple or equivalent) |
| 5.1.1(v) account deletion | in-app initiation required when accounts can be created |
| 5.1.1 privacy | purpose strings specific and truthful; request permissions in context |
| 4.0 design / 4.2 minimum functionality | web-wrapper apps rejected |
| Privacy manifest | `PrivacyInfo.xcprivacy` for app and SDKs; required-reason API declarations (UserDefaults, file timestamp, disk space, system boot time) |
Rejection playbook: read the Resolution Center message, answer in-thread with specifics, fix + resubmit; request a call for ambiguous cases; appeal via App Review Board only for clear misapplication.

## Automation (fastlane)

```ruby
lane :ios_beta do
  api_key = app_store_connect_api_key(key_id: ENV["ASC_KEY_ID"], issuer_id: ENV["ASC_ISSUER_ID"], key_content: ENV["ASC_KEY_P8"], is_key_content_base64: true)
  match(type: "appstore", readonly: true, api_key: api_key)
  sh("flutter build ipa --release --export-options-plist=ios/ExportOptions.plist")
  upload_to_testflight(api_key: api_key, ipa: "../build/ios/ipa/App.ipa", skip_waiting_for_build_processing: true)
end
lane :ios_release { deliver(api_key: api_key, submit_for_review: false, automatic_release: false, phased_release: true, force: true) }
```
Submit for review only with explicit approval.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `No signing certificate "iOS Distribution" found` | CI has no cert | `match`, import p12 into temp keychain |
| `Provisioning profile doesn't include entitlement` | capability missing in App ID | enable, regenerate profile |
| Upload ok but no build appears | processing/rejected silently: check email | e.g. missing privacy manifest or SDK version |
| ITMS-90683 missing purpose string | API use without Info.plist key | add usage description |
| ITMS-91053 missing API declaration | required-reason API without manifest entry | update `PrivacyInfo.xcprivacy` (or plugin) |
| Black screen on review device | scene lifecycle incomplete | follow current iOS guide |

## Checklist

- [ ] Signing through ASC API key/match; no certs in repo
- [ ] Privacy manifests + App Privacy answers + usage strings agree
- [ ] Demo account and review notes supplied
- [ ] dSYMs uploaded; phased release chosen
- [ ] Submission performed by a human
