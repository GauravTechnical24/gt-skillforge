# Authoring plugins: federated layout, packages, publishing

Read when: creating a reusable plugin or package, splitting platform implementations, writing the example app/tests, or publishing to pub.dev or a private registry.
Targets: Flutter 3.50, pub.dev publishing (verify `dart pub publish` flags). Sources: docs.flutter.dev/packages-and-plugins/developing-packages, dart.dev/tools/pub/publishing.

## Package type decision

| Type | When | Create |
|---|---|---|
| Dart package | pure Dart logic | `flutter create --template=package x` / `dart create -t package x` |
| Plugin (single-package) | one maintainer, simple | `flutter create --template=plugin --platforms=android,ios x` |
| Federated plugin | several platforms/owners, web/desktop impls | split packages below |
| FFI plugin | native C library | `flutter create --template=plugin_ffi x` (hooks-based template when available: verify) |
| In-app internal package | modularisation | `packages/` + path deps or pub workspaces |

## Federated layout

```
my_plugin/                         # app-facing: public API, endorses implementations
my_plugin_platform_interface/      # abstract class extends PlatformInterface, MethodChannel default
my_plugin_android/  my_plugin_ios/  my_plugin_web/  my_plugin_windows/ ...
```
`my_plugin/pubspec.yaml`:
```yaml
flutter:
  plugin:
    platforms:
      android: { default_package: my_plugin_android }
      ios:     { default_package: my_plugin_ios }
      web:     { default_package: my_plugin_web }
dependencies:
  my_plugin_platform_interface: ^1.0.0
  my_plugin_android: ^1.0.0
```
Implementation package:
```yaml
flutter:
  plugin:
    implements: my_plugin
    platforms:
      android: { package: com.example.my_plugin_android, pluginClass: MyPluginAndroid, dartPluginClass: MyPluginAndroid }
```
Interface:
```dart
abstract class MyPluginPlatform extends PlatformInterface {
  MyPluginPlatform() : super(token: _token);
  static final Object _token = Object();
  static MyPluginPlatform _instance = MethodChannelMyPlugin();
  static MyPluginPlatform get instance => _instance;
  static set instance(MyPluginPlatform i) { PlatformInterface.verify(i, _token); _instance = i; }
  Future<String?> platformVersion() => throw UnimplementedError();
}
```
Impl registers: `static void registerWith() { MyPluginPlatform.instance = MyPluginAndroid(); }` (Dart-only impl) or via native plugin class. Use Pigeon inside implementations. Interface changes = breaking for implementations: keep `platform_interface` additive, bump with care; `plugin_platform_interface` verifies instances (`mockito`/`MockPlatformInterfaceMixin` in tests).

## Native plugin rules

| Platform | Rule |
|---|---|
| Android | Kotlin, `FlutterPlugin` + `ActivityAware`; `namespace` in `build.gradle`; minSdk documented; no hard deps on app code; consumer ProGuard rules in `consumer-rules.pro`; support AGP 9 / Gradle 9 (test with the example app) |
| iOS/macOS | Swift; **Swift Package Manager** layout (`ios/my_plugin/Package.swift`) plus podspec while CocoaPods still supported (verify current policy); privacy manifest `PrivacyInfo.xcprivacy` in resource bundle; min iOS 15 |
| Web | `package:web`, `dart:js_interop`; `registerWith(Registrar)` |
| Windows/Linux | C++ / GObject; document toolchains |
Never require the app to edit native files beyond manifest permissions documented in README.

## Example app and tests

`example/` exercises every API on a real device; integration tests in `example/integration_test`. Unit tests for Dart; native tests: `android/src/test`, `example/ios/RunnerTests`. CI matrix builds the example for each platform (including `flutter build web`, `windows`, `linux` on proper runners).

## Publishing

Checklist files: `pubspec.yaml` (`version`, `description` 60-180 chars, `repository`, `issue_tracker`, `topics`, `screenshots`, `funding`), `README.md` (install, platform setup, usage), `CHANGELOG.md` (each version), `LICENSE` (OSI), `example/`, dartdoc comments on public API (`public_member_api_docs` lint).
```
dart pub publish --dry-run      # validates; fix all warnings
dart pub publish                # human step: needs login; do not run without approval
```
Version with semver; breaking = major; keep constraints wide (`>=2.0.0 <4.0.0`); publish in dependency order (interface → impls → app-facing). Automated publishing from GitHub Actions via OIDC (pub.dev "Automated publishing", tags like `v1.2.3`) avoids long-lived tokens (verify setup on pub.dev admin page). Private: `publish_to: https://registry.example.com` or `none`; use `hosted` deps with tokens from `dart pub token add` (never commit tokens).
Pana score: `dart pub global activate pana && pana .` (documentation, platform support, null safety, static analysis).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `No implementation found` on a platform | missing `default_package`/`implements` | fix pubspec plugin block |
| iOS pod install fails for consumers | podspec deployment target / missing resource bundle | align with Flutter min |
| Build fails on AGP 9 | Groovy DSL/old APIs | update plugin build files; test |
| pub.dev score drops | no docs/example/license | add |
| Consumers get new platform interface break | non-additive change | deprecate, add, bump major only with migration notes |

## Checklist

- [ ] Platform interface additive; token verified
- [ ] Each platform declares min OS and permissions in README
- [ ] Example app + integration tests run in CI
- [ ] `dart pub publish --dry-run` clean; changelog and docs complete
