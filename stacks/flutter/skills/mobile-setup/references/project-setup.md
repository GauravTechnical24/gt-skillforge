# New Flutter Project Setup and Configuration

Read when: creating a new project and baseline files.

## 1. Discover environment first

Run and record:
```bash
flutter --version
dart --version
flutter doctor -v
flutter devices
```

Check:
- Operating system and IDE.
- Android SDK, JDK/Gradle/Android Gradle Plugin compatibility as reported by current Flutter tooling.
- Xcode and iOS deployment support on macOS.
- Enabled Flutter platforms.
- CI runner capabilities.
- Existing repository changes before upgrades.

Never prescribe a fixed SDK/toolchain number from an old guide. Use current stable Flutter and the compatibility guidance for the installed release.

## 2. Create project

```bash
flutter create --org com.example --platforms=android,ios my_app
cd my_app
```

Adjust organization, app name, platforms, and package identifier before release. Do not rename identifiers casually after publishing.

## 3. Establish environments

Use explicit entrypoints or a configuration mechanism:
```text
lib/
  main_development.dart
  main_staging.dart
  main_production.dart
```

Example:
```dart
enum AppEnvironment { development, staging, production }

class AppConfig {
  const AppConfig({
    required this.environment,
    required this.apiBaseUrl,
  });

  final AppEnvironment environment;
  final String apiBaseUrl;
}
```

Build-time configuration is not a secret vault. Anything shipped in a client binary can be extracted. Never embed private backend credentials.

## 4. Dependencies

Before adding a package:
- Confirm current stable version and Flutter/Dart constraints.
- Check maintenance, license, platform support, issue history, and transitive dependencies.
- Read package documentation and changelog.
- Prefer official SDK capability when sufficient.
- Add only what the app needs.

Typical categories (not mandates):
- State management / DI.
- Routing.
- HTTP.
- JSON serialization.
- Local database.
- Secure storage.
- Logging/crash reporting.
- Testing utilities.

## 5. Baseline repository files

```text
README.md
CHANGELOG.md
analysis_options.yaml
.gitignore
.env.example                 # names/placeholders only, no secrets
docs/
lib/
test/
integration_test/
```

For an application, commit `pubspec.lock` to make dependency resolution reproducible. Do not commit `.dart_tool/`, build outputs, local secrets, signing files, or machine-specific caches.

## 6. Configuration checklist

- App identifiers and display names.
- Flavors/schemes and API endpoints.
- App icons and launch assets.
- Permissions with user-facing explanations.
- Deep links/universal links/app links.
- Localization and supported locales.
- Theme and design tokens.
- Logging and crash reporting.
- Feature flags with safe defaults.
- Signing and CI secret storage.
- Backup/data retention behavior.
- Platform minimum/target SDK requirements.

## 7. First vertical slice

Do not generate the entire application before validating the architecture. Implement one small feature end-to-end:
1. Model.
2. Service.
3. Repository.
4. Controller/ViewModel.
5. View.
6. Unit/widget tests.
7. Analyzer and build.

Review whether the boundaries make the feature easier to understand and test. Adjust before scaling to every feature.
