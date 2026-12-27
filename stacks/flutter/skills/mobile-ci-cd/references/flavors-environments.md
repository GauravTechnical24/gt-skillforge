# Flavors and environments (Flutter 3.50)

Read when: adding dev/staging/prod, white-label variants, per-environment app ids, icons, Firebase configs, or `--dart-define` config.
Targets: Flutter 3.50, AGP 9 (Kotlin DSL), Xcode schemes. Sources: docs.flutter.dev/deployment/flavors and /flavors-ios (verify; 3.50 also added Windows/Linux flavor guides).

## Layers

| Layer | Controls |
|---|---|
| Dart entrypoint `lib/main_<env>.dart` or one `main.dart` reading `AppConfig` | which config object is injected |
| `--dart-define-from-file=env/<env>.json` | compile-time constants: `API_BASE_URL`, public DSNs, defaults |
| Android `productFlavors` | applicationId suffix, app name, icon, `google-services.json`, manifest placeholders |
| iOS scheme + build configurations + xcconfig | bundle id, display name, icon set, `GoogleService-Info.plist` |

## Dart config

```dart
enum Env { dev, staging, prod }

class AppConfig {
  const AppConfig({required this.env, required this.apiBaseUrl, required this.enableLogging});
  factory AppConfig.fromEnvironment() => AppConfig(
        env: Env.values.byName(const String.fromEnvironment('ENV', defaultValue: 'dev')),
        apiBaseUrl: const String.fromEnvironment('API_BASE_URL'),
        enableLogging: const bool.fromEnvironment('ENABLE_LOGGING'),
      );
  final Env env;
  final String apiBaseUrl;
  final bool enableLogging;
}
```
`env/staging.json`: `{"ENV":"staging","API_BASE_URL":"https://api.staging.example.com","ENABLE_LOGGING":true}`.
`String.fromEnvironment` must be `const`. Fail fast: assert in `main` that `apiBaseUrl` is non-empty, else the app silently calls `""`. Defines are readable in the binary: public values only.
Run: `flutter run --flavor staging --dart-define-from-file=env/staging.json`. Commit IDE run configs (`.vscode/launch.json`) that mirror the CI flags.

## Android

`android/app/build.gradle.kts`:
```kotlin
android {
  flavorDimensions += "env"
  productFlavors {
    create("dev") {
      dimension = "env"; applicationIdSuffix = ".dev"
      resValue("string", "app_name", "MyApp Dev")
      manifestPlaceholders["deepLinkHost"] = "dev.example.com"
    }
    create("staging") { dimension = "env"; applicationIdSuffix = ".staging"; resValue("string", "app_name", "MyApp Stg") }
    create("prod")    { dimension = "env"; resValue("string", "app_name", "MyApp") }
  }
}
```
Manifest: `android:label="@string/app_name"`. Per-flavor resources: `android/app/src/dev/res/mipmap-*` (icons), `src/dev/google-services.json`. `--flavor X` maps to Gradle tasks `assembleXRelease`; the name must match exactly.

## iOS

1. Duplicate the Runner scheme per flavor (`dev`, `staging`, `prod`), mark Shared.
2. Create build configurations per flavor (`Debug-dev`, `Release-dev`, `Profile-dev`, ...): follow the naming rule in the Flutter iOS flavors guide (verify).
3. `ios/Flutter/dev.xcconfig` etc.: `PRODUCT_BUNDLE_IDENTIFIER=com.example.app.dev`, `APP_DISPLAY_NAME=MyApp Dev`; Info.plist uses `$(APP_DISPLAY_NAME)`.
4. Per-config icon: asset catalog `AppIcon-dev` plus `ASSETCATALOG_COMPILER_APPICON_NAME`.
5. Firebase: run-script build phase copies `config/<flavor>/GoogleService-Info.plist` into the bundle.
CocoaPods projects keep the `project 'Runner', {...}` configuration map in the Podfile; SwiftPM needs none.

## Tooling

| Tool | Does |
|---|---|
| `flutter_flavorizer` | generates Gradle/Xcode flavor setup from pubspec (verify maintenance and AGP 9 support) |
| `flutter_launcher_icons` | per-flavor icons (`flutter_launcher_icons-dev.yaml`) |
| `flutter_native_splash` | per-flavor splash (`flutter_native_splash-dev.yaml`) |
| `flutterfire configure` | per-flavor Firebase options (`--out=lib/firebase_options_dev.dart`, flavor-specific app ids) |
Generate once, review and commit native changes.

## Environment matrix

| | dev | staging | prod |
|---|---|---|---|
| Backend | local/dev | prod-like | prod |
| Crash/analytics | off or separate project | separate project | prod project |
| Logging | verbose | info | warnings |
| Signing | debug | upload key or ad-hoc | upload key / distribution |
| Distribution | local, Firebase App Distribution | TestFlight internal, Play internal | stores |
| Feature flags | all on | prod parity | gradual |
Use separate Firebase projects/Sentry environments so test data never pollutes prod. Deep-link hosts and OAuth redirect URIs differ per flavor: register each.

## Compile flavor vs runtime flag

Flavor: what changes binaries or ids. Remote Config/feature flags: behaviour per user or time. Never build a flavor per toggle. A dev menu (env info, forced test crash, API host switch) exists only when `AppConfig.env != Env.prod`, using a const condition so it tree-shakes.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| "no flavor" / wrong Gradle task | missing `--flavor` | pass it everywhere (scripts, IDE) |
| Wrong `google-services.json` used | file in `app/` root | per-flavor source set |
| iOS `scheme not found` | scheme not shared or misnamed | share, same name as flavor |
| Config values empty at runtime | forgot `--dart-define-from-file` | startup assert; shared scripts |
| Deep links open prod app from dev build | same host/applicationId | per-flavor hosts and ids |
| Debug icon in release | resources under build type not flavor | flavor source sets |
| Push topics mix across envs | same Firebase project | separate projects |

## Checklist

- [ ] Each env has distinct app id, name, icon, backend, crash project
- [ ] Config via defines, asserted at startup, no secrets inside
- [ ] Run configs and CI use identical flags (scripted)
- [ ] Deep links/OAuth redirects registered per flavor
