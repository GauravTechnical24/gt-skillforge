# Migrating to AGP 9 and current toolchain

Read when: upgrading AGP 8.x to 9.x, Gradle 8 to 9, Kotlin 2.x, or fixing build errors after an upgrade. Facts checked 2026-12; confirm against developer.android.com/build/releases/gradle-plugin and Gradle release notes (verify).

## Version matrix (verify)
| Tool | Target | Notes |
|---|---|---|
| AGP | 9.x | needs matching Gradle (see AGP release notes: 9.4/9.5 need Gradle 9.6) |
| Gradle | 9.5+ | Java 17+ to run; configuration cache is the preferred mode |
| JDK | 17 (21 recommended on CI) | `jvmToolchain(17)` |
| Kotlin | 2.4.x | K2 compiler; Compose compiler plugin versioned with Kotlin |
| KSP | matches Kotlin | KSP2 default |
| compileSdk | 37 (Compose 1.12+ needs it) | `targetSdk` 36 now, 37 before Aug 2027 |

## Upgrade order
1. Green build on current setup; commit.
2. Android Studio: **Tools > AGP Upgrade Assistant** (handles many steps).
3. Gradle wrapper: `./gradlew wrapper --gradle-version <x> --distribution-type bin`.
4. AGP, then Kotlin/KSP/Hilt/Room plugin versions in the catalog.
5. Run `./gradlew assembleDebug --warning-mode all`, fix deprecations, then `testDebugUnitTest lintDebug assembleRelease`.
6. Re-run Macrobenchmark and baseline profile generation.

## What changes in AGP 9 (verify each in release notes)
- **Built-in Kotlin:** `com.android.application`/`library` compile Kotlin itself. Remove `org.jetbrains.kotlin.android` from modules (and `kotlin-android` alias). Keep `kotlin-compose`, `kotlin-serialization`, `ksp` plugins. Configure through the `kotlin { }` extension (`compilerOptions`, `jvmToolchain`).
- **New DSL interfaces:** old `BaseExtension`/`android.defaultConfig` internals removed or restricted; convention plugins must use `ApplicationExtension`/`LibraryExtension`/`CommonExtension` types with the new generics. Read the "Remove variant API" / DSL sections of the release notes.
- **Temporary `android.*` flags in `gradle.properties`** from 8.x (e.g. non-transitive R class, final res ids) may be enforced or removed: delete stale ones and read the release notes' deprecation list (verify).
- **R8 full mode is the default** (verify other shrinker defaults).
- `kapt` still exists via the Kotlin plugin but is on the way out: move annotation processors to KSP.
- `buildConfig` and `aidl`/`renderscript` features are off by default: enable `buildFeatures { buildConfig = true }` where used.

## Typical errors
| Error | Cause | Fix |
|---|---|---|
| `The 'org.jetbrains.kotlin.android' plugin is no longer needed` | built-in Kotlin | remove plugin |
| `Cannot find 'kotlinOptions'` | removed DSL | `kotlin { compilerOptions { jvmTarget = JvmTarget.JVM_17 } }` |
| `Unresolved reference: BuildConfig` | feature off | `buildFeatures.buildConfig = true` |
| `Unsupported Gradle version` | wrapper behind | upgrade wrapper per matrix |
| Third-party plugin crash `NoSuchMethodError ... android.build.gradle` | plugin uses removed API | update plugin (Hilt, Firebase, Crashlytics, Sentry, Room, Protobuf, Play publisher) |
| `Dependency requires compileSdk 37` | library bump | raise compileSdk (not targetSdk) |
| `Java heap space` in R8 | larger graph | `org.gradle.jvmargs=-Xmx6g` |

## Android 17 / API 37 behavior upgrade (targetSdk 37)
- Orientation/aspect-ratio/resizability restrictions are ignored on large screens (>=600dp smallest width): remove locks, test resizing.
- Re-read the official "Behavior changes: apps targeting Android 17" page and test with the app compat framework (Developer options > App Compatibility Changes) before bumping targetSdk (verify content).
- Bump order: compileSdk first, run tests, then targetSdk behind a feature branch, then staged rollout.

## Migration from `kapt`/`buildSrc`/`.gradle` Groovy
| From | To |
|---|---|
| `kapt` | `ksp` for Hilt, Room, Moshi codegen |
| `buildSrc` | `build-logic` included build |
| Groovy `build.gradle` | `build.gradle.kts` |
| `dependencies { classpath }` in root | `plugins { alias(...) apply false }` |
| `jcenter()`, `maven { http }` | removed; `google()`, `mavenCentral()` |
| `android.useAndroidX/enableJetifier` | AndroidX only; remove Jetifier, replace support libs |

## Pitfalls
- Upgrading AGP, Kotlin, Gradle and compileSdk in one commit: bisect impossible. One bump per commit.
- Upgrading Studio but not CI JDK: CI fails on class version.
- Ignoring deprecation warnings: they become errors in the next major.

## Checklist
- [ ] `--warning-mode all` clean
- [ ] Release build + baseline profile regenerated and verified
- [ ] CI image uses same JDK/Gradle; Gradle wrapper checksum committed
- [ ] Third-party Gradle plugins all AGP-9 compatible
