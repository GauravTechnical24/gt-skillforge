# Google Play release procedure

Read when: first Play submission, signing/Play App Signing setup, Play Console forms, tracks, policy declarations, or automating uploads.
Targets: Flutter 3.50 `appbundle`, Play Console (UI changes often; verify). Dated policy requirements live in `store-requirements.md`.

## One-time setup

1. Developer account; app created with permanent `applicationId` (flavor-specific). Personal accounts created after Nov 2023 must run a closed test with ≥12 testers for 14 days before production (verify current requirement).
2. **Play App Signing**: Google holds the app signing key; you hold an **upload key**.
```bash
keytool -genkeypair -v -keystore upload-keystore.jks -storetype JKS -keyalg RSA -keysize 2048 -validity 10000 -alias upload
```
Store the keystore + passwords in a vault and CI secrets; never commit. `android/key.properties` (gitignored):
```
storeFile=/abs/path/upload-keystore.jks
storePassword=...
keyAlias=upload
keyPassword=...
```
`android/app/build.gradle.kts` (AGP 9):
```kotlin
val keystoreProps = Properties().apply { rootProject.file("key.properties").takeIf { it.exists() }?.inputStream()?.use(::load) }
android {
  signingConfigs { create("release") {
    keystoreProps["storeFile"]?.let { storeFile = file(it as String) }
    storePassword = keystoreProps["storePassword"] as String?; keyAlias = keystoreProps["keyAlias"] as String?; keyPassword = keystoreProps["keyPassword"] as String?
  } }
  buildTypes { release { signingConfig = signingConfigs.getByName("release"); isMinifyEnabled = true; isShrinkResources = true
    proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro") } }
}
```
Lost upload key: request a reset in Play Console (App integrity), so back it up anyway.

## Build

```bash
flutter build appbundle --release --flavor prod -t lib/main_prod.dart \
  --dart-define-from-file=env/prod.json --obfuscate --split-debug-info=build/symbols/$VER
# output: build/app/outputs/bundle/prodRelease/app-prod-release.aab
```
Check: `bundletool build-apks --bundle=app.aab --output=app.apks --mode=universal` and install on a device; `aapt2 dump badging` for targetSdk; verify 64-bit libs, 16 KB alignment (`zipalign -c -P 16 -v 4 app.apk` verify) and native debug symbols (`ndk` `debugSymbolLevel = "SYMBOL_TABLE"|"FULL"`).

## Console tasks (human steps)

| Area | What |
|---|---|
| App content | privacy policy URL, ads, target audience, content rating questionnaire, news/health/finance declarations as applicable |
| **Data safety** | collection/sharing per SDK (Firebase, analytics, ads): match actual behaviour; update when adding SDKs |
| Permissions declarations | sensitive permissions (SMS, call log, background location, `MANAGE_EXTERNAL_STORAGE`, photo/video access), **foreground service types** declarations |
| Store listing | title ≤30, short ≤80, full ≤4000, 2-8 phone screenshots (+ 7"/10" tablets and foldables improve eligibility), feature graphic 1024×500, icon 512×512 |
| Testing tracks | internal (≤100, instant) → closed → open → production |
| Pre-launch report | automated device crawl: read crash/accessibility findings |
| Release | add AAB, release name, notes per language, rollout % |
| Android vitals | monitor ANR/crash; thresholds matter to ranking |

## Automation (fastlane supply or Gradle Play Publisher)

```ruby
lane :android_internal do
  upload_to_play_store(track: "internal", aab: "../build/app/outputs/bundle/prodRelease/app-prod-release.aab",
    json_key: ENV["PLAY_JSON_KEY_PATH"], skip_upload_metadata: true, skip_upload_images: true, release_status: "completed")
end
lane :android_promote { upload_to_play_store(track: "internal", track_promote_to: "production", rollout: "0.05", json_key: ENV["PLAY_JSON_KEY_PATH"]) }
```
Service account: Google Cloud service account JSON with Play Console API access (Users and permissions → invite, minimal "Release manager" role); store JSON as CI secret. First upload of a new app must be manual in the console.

## Policy gotchas

- targetSdk deadline (API 36 since 2026-08-31; see store-requirements) → raise targetSdk before the deadline or the update is blocked.
- Deceptive permissions, background location, SMS/call log, accessibility API use, `QUERY_ALL_PACKAGES` need justification.
- Account deletion: in-app path + web URL required if accounts are created in-app.
- Families policy, ads SDK certification for child-directed apps.
- Billing: digital goods through Play Billing.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `You uploaded an APK signed with the wrong key` | wrong keystore/alias | use registered upload key |
| App crashes only from Play | R8/signing/ABI split differences | test the bundletool-generated APK from the AAB |
| Rejected: policy | data safety mismatch | audit SDK data; update form |
| Missing deobfuscation warning | mapping/native symbols not uploaded | upload `mapping.txt` (auto for AAB) and symbols zip |
| Upload fails: versionCode used | duplicate | increment |

## Checklist

- [ ] Upload key backed up; Play App Signing on
- [ ] AAB tested via bundletool on device, release mode
- [ ] Data safety, permissions, FGS declarations current
- [ ] Mapping + native symbols + Dart symbols uploaded
- [ ] Rollout % and halt criteria set (human submits)
