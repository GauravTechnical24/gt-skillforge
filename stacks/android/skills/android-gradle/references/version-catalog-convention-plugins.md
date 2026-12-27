# Version catalogs, multi-module builds and convention plugins

Read when: creating/refactoring `libs.versions.toml`, adding modules, or removing duplicated build logic. Targets Gradle 9.x, AGP 9.x (verify exact versions at developer.android.com/build/releases/gradle-plugin).

## Catalog layout `gradle/libs.versions.toml`
```toml
[versions]
agp = "9.x.y"                  # verify
kotlin = "2.4.x"               # verify
ksp = "2.4.x-x.y.z"            # KSP version must match Kotlin (verify)
composeBom = "2026.12.00"
coroutines = "1.10.2"          # verify
[libraries]
androidx-compose-bom = { module = "androidx.compose:compose-bom", version.ref = "composeBom" }
androidx-compose-ui = { module = "androidx.compose.ui:ui" }                    # version from BOM
androidx-compose-material3 = { module = "androidx.compose.material3:material3" }
kotlinx-coroutines-test = { module = "org.jetbrains.kotlinx:kotlinx-coroutines-test", version.ref = "coroutines" }
[bundles]
compose = ["androidx-compose-ui", "androidx-compose-material3"]
[plugins]
android-application = { id = "com.android.application", version.ref = "agp" }
android-library = { id = "com.android.library", version.ref = "agp" }
kotlin-compose = { id = "org.jetbrains.kotlin.plugin.compose", version.ref = "kotlin" }
kotlin-serialization = { id = "org.jetbrains.kotlin.plugin.serialization", version.ref = "kotlin" }
ksp = { id = "com.google.devtools.ksp", version.ref = "ksp" }
```
- Group by `versions` families (one `ref` for libs released together). Accessors: `libs.androidx.compose.ui` (dashes -> dots), `libs.plugins.ksp`, `libs.versions.kotlin.get()`.
- Compose BOM: `implementation(platform(libs.androidx.compose.bom))`; also `androidTestImplementation(platform(...))`.
- Never use `+` or `latest.release`. Update with Renovate/Dependabot (catalog supported) and read changelogs for major bumps.
- Use `[bundles]` only for tightly coupled sets; unnecessary bundles hide dependencies.
- Multi-repo shared catalogs: `dependencyResolutionManagement { versionCatalogs { create("libs") { from("group:catalog:1.0") } } }`.

## `settings.gradle.kts`
```kotlin
pluginManagement { repositories { google { content { includeGroupByRegex("com\\.android.*|com\\.google.*|androidx.*") } }; mavenCentral(); gradlePluginPortal() }
                   includeBuild("build-logic") }
dependencyResolutionManagement {
    repositoriesMode = RepositoriesMode.FAIL_ON_PROJECT_REPOS
    repositories { google(); mavenCentral() }
}
plugins { id("org.gradle.toolchains.foojay-resolver-convention") version "1.0.0" }   // verify
enableFeaturePreview("TYPESAFE_PROJECT_ACCESSORS")
include(":app", ":core:data", ":core:ui", ":feature:feed")
```
Typesafe accessors: `implementation(projects.core.data)`.

## Convention plugins (`build-logic/`)
```
build-logic/
  settings.gradle.kts      // dependencyResolutionManagement { versionCatalogs { create("libs") { from(files("../gradle/libs.versions.toml")) } } }
  convention/build.gradle.kts   // `kotlin-dsl`; compileOnly(libs.android.gradlePlugin, libs.kotlin.gradlePlugin)
  convention/src/main/kotlin/AndroidLibraryConventionPlugin.kt
```
```kotlin
class AndroidLibraryConventionPlugin : Plugin<Project> {
    override fun apply(target: Project) = with(target) {
        pluginManager.apply("com.android.library")
        extensions.configure<LibraryExtension> {
            compileSdk = 37
            defaultConfig.minSdk = 26
            compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
            lint { warningsAsErrors = true; checkDependencies = true }
        }
        // With AGP 9 built-in Kotlin: configure via the `kotlin {}` extension; do not apply kotlin-android.
    }
}
```
Register in `convention/build.gradle.kts`: `gradlePlugin { plugins { register("androidLibrary") { id = "app.android.library"; implementationClass = "AndroidLibraryConventionPlugin" } } }`.
Typical set: `app.android.application`, `app.android.library`, `app.android.compose`, `app.android.hilt`, `app.android.feature`, `app.jvm.library`. Convention plugins configure; modules declare only dependencies + namespace.
AGP 9 changed DSL/built-in Kotlin: the `CommonExtension` generics differ from AGP 8 (verify against Now in Android's current `build-logic`, which tracks the latest AGP).

## Module hygiene
| Do | Why |
|---|---|
| `namespace` per module, no `package=` in manifests | AGP requirement |
| `implementation` over `api` | faster incremental builds |
| `:core:model` pure Kotlin (`kotlin("jvm")`) | fastest, testable |
| feature modules never depend on each other | parallel builds, ownership |
| `:app` only wires DI and nav | small |
| `testFixtures` for shared fakes | avoids test-only modules |

## Build speed
```properties
org.gradle.jvmargs=-Xmx4g -XX:+UseParallelGC
org.gradle.parallel=true
org.gradle.caching=true
org.gradle.configuration-cache=true
```
Diagnose: `./gradlew assembleDebug --scan`, `--profile`; dependency insight: `./gradlew :app:dependencyInsight --dependency okhttp --configuration releaseRuntimeClasspath`. Remote build cache on CI. Avoid `buildSrc` (invalidates everything); use `build-logic` included build.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `Unresolved reference: libs` in build-logic | catalog not wired in its settings | `from(files("../gradle/libs.versions.toml"))` |
| KSP "incompatible Kotlin" | KSP version != Kotlin | pick matching KSP release |
| Configuration cache failures | tasks capture `Project` | use providers/`Property`, fix flagged plugin |
| Duplicate class errors | two versions via transitive | `dependencyInsight`, `constraints { }` or BOM |
| Catalog accessor missing | alias with `_`/uppercase mismatch | `-`/`_`/`.` map to `.`; rebuild |

## Checklist
- [ ] No hard-coded versions in module scripts
- [ ] Convention plugins own SDK/JDK/lint config
- [ ] Configuration cache and build cache enabled and green on CI
- [ ] Dependency updates automated
