# fastlane, signing and secrets for Flutter

Read when: writing fastlane lanes, setting up `match`, handling Android keystores/Play service accounts in CI, or uploading symbols and metadata.
Targets: fastlane 2.x (pin in `Gemfile`; verify current), Ruby 3.x, Flutter 3.50. Source: docs.fastlane.tools, docs.flutter.dev/deployment/cd (verify).

## Layout

```
android/fastlane/{Appfile,Fastfile}      ios/fastlane/{Appfile,Fastfile,Matchfile}
Gemfile  (gem "fastlane"; commit Gemfile.lock)
```
Run with `bundle exec fastlane <lane>`. Install: `bundle config set path vendor/bundle && bundle install` (cache `vendor/bundle`).

## Android Fastfile

```ruby
default_platform(:android)
platform :android do
  desc "Build signed AAB"
  lane :build do |o|
    sh("flutter build appbundle --release --flavor #{o[:flavor] || 'prod'} -t lib/main.dart " \
       "--dart-define-from-file=../env/#{o[:flavor] || 'prod'}.json --build-number=#{o[:build]} --obfuscate --split-debug-info=../build/symbols")
  end
  lane :beta do |o|
    build(o)
    upload_to_play_store(track: "internal", aab: "../build/app/outputs/bundle/prodRelease/app-prod-release.aab",
      json_key_data: ENV.fetch("PLAY_JSON_KEY"), skip_upload_metadata: true, skip_upload_changelogs: false)
  end
end
```
Signing config reads `key.properties` produced from secrets:
```bash
echo "$UPLOAD_KEYSTORE_B64" | base64 -d > android/upload-keystore.jks
cat > android/key.properties <<EOP
storeFile=$PWD/android/upload-keystore.jks
storePassword=$KEYSTORE_PASSWORD
keyAlias=$KEY_ALIAS
keyPassword=$KEY_PASSWORD
EOP
```
Delete both files at job end (`if: always()`), never echo secrets, mask with `::add-mask::`.

## iOS Fastfile

```ruby
platform :ios do
  before_all { setup_ci if ENV["CI"] }                      # temp keychain
  lane :beta do |o|
    key = app_store_connect_api_key(key_id: ENV["ASC_KEY_ID"], issuer_id: ENV["ASC_ISSUER_ID"], key_content: ENV["ASC_KEY_P8_B64"], is_key_content_base64: true)
    match(type: "appstore", readonly: is_ci, api_key: key)
    sh("flutter build ipa --release --flavor prod --build-number=#{o[:build]} --export-options-plist=ios/ExportOptions.plist")
    upload_to_testflight(api_key: key, ipa: "../build/ios/ipa/App.ipa", skip_waiting_for_build_processing: true, changelog: File.read("../CHANGELOG_LATEST.md"))
    upload_symbols_to_crashlytics(dsym_path: "../build/ios/archive/Runner.xcarchive/dSYMs", gsp_path: "Runner/GoogleService-Info.plist") # verify path/flavor
  end
end
```
`flutter build ipa` signs with the profile named in ExportOptions; with `match`, use `update_code_signing_settings` or manual signing + `mapping`. Alternatively `build_app` (gym) on the Xcode archive after `flutter build ios --release --no-codesign`.

## match

`Matchfile`:
```ruby
git_url("git@github.com:org/certs-private.git")
storage_mode("git")      # or "s3"/"google_cloud"
type("appstore")
app_identifier(["com.example.app", "com.example.app.staging"])
```
- First run locally with admin rights: `fastlane match appstore` (creates cert + profile, encrypts with `MATCH_PASSWORD`).
- CI runs `readonly: true`; certs rotate yearly: `fastlane match nuke` only with a plan.
- Types: `development`, `adhoc` (device registry), `appstore`. New devices: `register_devices` + `match adhoc --force_for_new_devices`.
- Private cert repo with deploy key; `MATCH_PASSWORD` in CI secrets.

## Secrets inventory

| Secret | Used for | Notes |
|---|---|---|
| `UPLOAD_KEYSTORE_B64`, store/key passwords | Android signing | back up offline |
| `PLAY_JSON_KEY` | Play API | service account with least role |
| `ASC_KEY_ID`, `ASC_ISSUER_ID`, `ASC_KEY_P8_B64` | App Store Connect API | role "App Manager" or finer |
| `MATCH_PASSWORD`, `MATCH_GIT_PRIVATE_KEY` | match repo | |
| `FIREBASE_TOKEN`/service account | App Distribution, symbols | prefer WIF/service account |
| Sentry auth token | symbol upload | org-scoped, minimal |
Rotate on staff changes; use environment-scoped secrets with required reviewers for prod; audit logs.

## Other useful actions

| Action | Use |
|---|---|
| `firebase_app_distribution` | tester builds for dev/staging |
| `increment_build_number` / `flutter_version` plugin | version control (prefer CI numbers) |
| `upload_to_play_store(rollout:)` / `deliver(phased_release:)` | staged rollouts |
| `slack`/`notification` | status |
| `changelog_from_git_commits` | draft notes (review before publish) |
| `supply` metadata dir | Play listing in git |

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `Could not find file ../build/...` | relative path from `fastlane/` dir | paths relative to fastlane folder |
| `security: SecKeychainItemImport` errors | no CI keychain | `setup_ci` |
| `match` "profile doesn't match bundle id" | flavor ids not in Matchfile | list all ids |
| Play upload `apk/aab not signed` | key.properties not applied | check Gradle signingConfig reading, release buildType |
| Upload rejected: build exists | build number | pass from CI |
| `invalid base64` | newline in secret | `base64 -w0` when creating |
| Fastlane prompts for 2FA | using Apple ID instead of API key | switch to API key |

## Checklist

- [ ] fastlane + Ruby pinned; lanes runnable locally
- [ ] API keys/service accounts, not personal passwords
- [ ] Signing files created from secrets and removed after job
- [ ] Symbols uploaded each release
