# R8, signing and release build config

Read when: configuring release build types, keep rules, signing, flavors, size/native libs, or debugging a release-only crash. Targets AGP 9.x, R8 full mode (default) (verify).

## Build types
```kotlin
android {
    buildFeatures { buildConfig = true }
    signingConfigs {
        create("release") {
            storeFile = file(providers.environmentVariable("KEYSTORE_PATH").orNull ?: "unused.jks")
            storePassword = providers.environmentVariable("KEYSTORE_PASSWORD").orNull
            keyAlias = providers.environmentVariable("KEY_ALIAS").orNull
            keyPassword = providers.environmentVariable("KEY_PASSWORD").orNull
        }
    }
    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            signingConfig = signingConfigs.getByName("release")
            ndk { debugSymbolLevel = "FULL" }          // native symbols in the bundle for Play crash reports
        }
        create("benchmark") { initWith(getByName("release")); signingConfig = signingConfigs.getByName("debug"); matchingFallbacks += "release"; isDebuggable = false }
        debug { applicationIdSuffix = ".debug"; isPseudoLocalesEnabled = true }
    }
}
```
Secrets only from env/CI secrets or `~/.gradle/gradle.properties`; never commit `*.jks`, `keystore.properties`. Prefer Play App Signing: you hold an **upload key**, Google holds the app signing key; a lost upload key can be reset via Play Console.

## R8 rules
- Libraries ship consumer rules (Retrofit, OkHttp, Room, Hilt, kotlinx.serialization, Coil, Compose): add none for them.
- Keep only what reflection touches:
```
# app-specific reflection / JNI
-keep class com.example.app.model.remote.** { *; }           # only if parsed reflectively (Gson/Moshi reflection)
-keepclassmembers class * { @com.example.Keep *; }
-keepattributes Signature, *Annotation*, InnerClasses, EnclosingMethod
-keepattributes SourceFile, LineNumberTable                   # readable stack traces
-renamesourcefileattribute SourceFile
```
- Prefer codegen (kotlinx.serialization, Moshi codegen, Room, Hilt) over reflection; then no rules needed.
- Gson with reflection requires keeping DTO fields: annotate `@SerializedName` and keep classes, or migrate off Gson.
- Narrow rules: `-keep` > `-keepnames` > `-keepclassmembers`; never `-keep class ** { *; }`, never `-dontoptimize` globally.
- Debug rule effects: `-printusage`, `-printconfiguration`, `build/outputs/mapping/release/{mapping,usage,configuration}.txt`; trace a stack trace with `retrace` (Play does this when mapping is uploaded: bundles carry mapping automatically).
- R8 full mode is the default in current AGP (verify); rules written for the old compat mode may need explicit `-keep` for default constructors.

## Flavors & variants
- Use `productFlavors` only for real distribution/config differences (`dev`/`prod` backend, `play`/`foss`). Declare `flavorDimensions += "env"`.
- Config via `buildConfigField("String","API_URL","\"https://api.example.com\"")`; non-secret only (BuildConfig is decompilable). Per-env Firebase files in `src/<flavor>/google-services.json`.
- Variants filter: `androidComponents { beforeVariants { if (it.name == "devRelease") it.enable = false } }`.

## Versioning
```kotlin
defaultConfig { versionCode = providers.environmentVariable("BUILD_NUMBER").map(String::toInt).getOrElse(1); versionName = "1.8.0" }
```
`versionCode` strictly increases per Play upload (max 2.1 B). Tag releases `v1.8.0`; version name from git tag in CI.

## Native, size and policy
- 16 KB page size: native libs (`.so`) must be 16 KB-aligned (NDK r28+ default, AGP 8.5.1+ zip alignment); verify with `check_elf_alignment.sh` / APK Analyzer; required for targetSdk 35+ updates on Play (verify current deadline).
- `android.bundle.enableUncompressedNativeLibs` default; `splits` not needed with AAB (language/density/ABI splits automatic).
- Size audit: Build > Analyze APK; `bundletool build-apks --bundle=app.aab --mode=universal` (or `--connected-device`) and `du`.
- Remove unused: resource shrinking with `tools:keep`/`tools:discard` in `res/raw/keep.xml`; `resourceConfigurations`/`androidResources.localeFilters += listOf("en","de")` (verify DSL name in AGP 9).

## Verify the release build
```bash
./gradlew :app:bundleRelease :app:lintRelease
./gradlew :app:assembleRelease                      # install and smoke-test main flows
bundletool build-apks --bundle=app/build/outputs/bundle/release/app-release.aab --output=out.apks --connected-device
bundletool install-apks --apks=out.apks
```
Smoke list: login, deep link, push, serialization-heavy screen, WebView, share intent, process death/restore.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Release crash `ClassNotFoundException`/`NoSuchMethod` | reflection target stripped | narrow keep rule; read `usage.txt` |
| JSON fields null in release only | field names obfuscated (Gson/Moshi reflect) | codegen or keep + `@SerializedName` |
| Stack traces unreadable | no mapping uploaded | AAB includes mapping; Crashlytics plugin `mappingFileUploadEnabled` |
| Play "upload key mismatch" | signed with wrong keystore | use upload key; request reset |
| `Execution failed for lintVitalRelease` | lint error in release | fix; do not disable `lintVital` |
| Build passes, app too big | no shrink, big PNGs | WebP/AVIF, vector, R8, AAB |

## Checklist
- [ ] minify + shrinkResources on; mapping & native symbols uploaded
- [ ] Secrets absent from repo/BuildConfig; signing via env
- [ ] Release APK/AAB smoke-tested on a device
- [ ] versionCode automated; tag per release
