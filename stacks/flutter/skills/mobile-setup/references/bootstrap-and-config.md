# Bootstrap, flavors and runtime config

Read when: writing `main.dart`/`bootstrap`, adding flavors (dev/staging/prod), wiring `--dart-define-from-file`, app icons/splash, or build-time versioning.
Targets: Flutter 3.50 / Dart 3.14, Riverpod 3. `flutter_native_splash`, `flutter_launcher_icons` (verify versions and AGP 9/SwiftPM compatibility).

## Entrypoints and config

```
lib/
  main_dev.dart  main_stg.dart  main_prod.dart       # each: bootstrap(AppConfig.dev())
  app/bootstrap.dart  app/config.dart  app/app.dart
config/dev.json  config/stg.json  config/prod.json    # non-secret values only
```
```dart
// app/config.dart
enum Env { dev, stg, prod }
class AppConfig {
  const AppConfig({required this.env, required this.apiUrl, this.sentryDsn = '', this.enableLogging = false});
  final Env env; final String apiUrl; final String sentryDsn; final bool enableLogging;

  factory AppConfig.fromEnvironment() => AppConfig(
        env: Env.values.byName(const String.fromEnvironment('ENV', defaultValue: 'dev')),
        apiUrl: const String.fromEnvironment('API_URL'),
        sentryDsn: const String.fromEnvironment('SENTRY_DSN'),
      );
}

// app/bootstrap.dart
Future<void> bootstrap(AppConfig config) async {
  WidgetsFlutterBinding.ensureInitialized();
  assert(config.apiUrl.isNotEmpty, 'API_URL missing: run with --dart-define-from-file');
  await initLogging(config);
  installErrorHooks();
  final prefs = await SettingsStore.preload();                    // theme, locale before first frame
  runApp(ProviderScope(
    overrides: [appConfigProvider.overrideWithValue(config), settingsStoreProvider.overrideWithValue(prefs)],
    observers: [AppObserver()],
    child: const App(),
  ));
}
```
`String.fromEnvironment` must be `const`. Defines are visible in the binary: public identifiers only (no secrets, see security skill).

## Running with config

```
flutter run -t lib/main_dev.dart --dart-define-from-file=config/dev.json
flutter build appbundle -t lib/main_prod.dart --release --dart-define-from-file=config/prod.json
```
Store run configs in VS Code `launch.json` / Android Studio run configurations committed to the repo (`.vscode/launch.json`).

## Native flavors (different app ids, icons, names)

Flutter supports `--flavor <name>` mapped to Android product flavors and iOS schemes/configurations.

Android (`android/app/build.gradle.kts`, verify DSL for AGP 9):
```kotlin
android {
  flavorDimensions += "env"
  productFlavors {
    create("dev")  { dimension = "env"; applicationIdSuffix = ".dev";  resValue("string", "app_name", "MyApp Dev") }
    create("stg")  { dimension = "env"; applicationIdSuffix = ".stg";  resValue("string", "app_name", "MyApp Stg") }
    create("prod") { dimension = "env"; resValue("string", "app_name", "MyApp") }
  }
}
```
Manifest uses `android:label="@string/app_name"`. Flavor-specific resources/`google-services.json` under `android/app/src/<flavor>/`.
iOS: duplicate build configurations (Debug-dev, Release-dev, …) + schemes per flavor with matching `.xcconfig` (`PRODUCT_BUNDLE_IDENTIFIER`, `APP_DISPLAY_NAME`), Flutter finds scheme by flavor name (`Runner` scheme named `dev`). Flavor-specific `GoogleService-Info.plist` copied by a Run Script phase. Verify the current Flutter flavors guide for exact steps (docs.flutter.dev/deployment/flavors).
```
flutter run --flavor dev -t lib/main_dev.dart --dart-define-from-file=config/dev.json
```
Flavor tools (`flutter_flavorizr`) automate this; review generated native changes before trusting them (verify compatibility).
Assets per flavor: `assets-for-flavors` section in pubspec (verify key name).

## Splash and icons

`flutter_native_splash` + `flutter_launcher_icons` configured in `pubspec.yaml`/separate YAML per flavor; Android 12+ splash uses the system splash API (icon + background color); adaptive icons (foreground/background/monochrome for themed icons). Regenerate with `dart run flutter_native_splash:create` / `dart run flutter_launcher_icons`. Keep generated native files committed.

## First-frame readiness

Do only what the first frame needs before `runApp` (prefs for theme/locale, Firebase init if push-critical). Defer others (analytics warm-up, remote config fetch, cache cleanup) to after first frame: `WidgetsBinding.instance.addPostFrameCallback` or a `startupProvider` that shows splash until `AsyncData`. Keep native splash visible with `FlutterNativeSplash.preserve/remove` only if the async gap is brief (<1 s).

## Build metadata

`pubspec.yaml version: 1.4.0+27` (name+build). CI overrides with `--build-name/--build-number`. Show version via `package_info_plus`; attach to crash reports and `X-App-Version` header. `--obfuscate --split-debug-info=build/symbols` in release and archive symbols.

## Feature flags and remote config

Local flags in `AppConfig` (compile-time) for flavor features; remote flags (Firebase Remote Config/own endpoint) fetched with defaults and TTL, exposed as provider; never block startup on fetch; cache last known values.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Empty API URL at runtime | forgot `--dart-define-from-file` | assert in bootstrap, run configs in repo |
| `String.fromEnvironment` returns default in tests | no defines in `flutter test` | pass `--dart-define-from-file` or override config provider |
| Flavor not found | scheme/product flavor name mismatch | align names, check `flutter run --flavor` error |
| Wrong Firebase project | config files not flavor-scoped | per-flavor placement + build phase |
| White flash before first frame | theme loaded late | preload prefs, native splash color |
| Release crashes only | obfuscation/R8 | keep rules, test release builds |

## Checklist

- [ ] One bootstrap; config via defines; assertions for missing values
- [ ] Flavors differ in app id, name, icon, backend, Firebase config
- [ ] Preload only first-frame essentials
- [ ] Version/build number automated; symbols archived
- [ ] No secrets in defines or repo
