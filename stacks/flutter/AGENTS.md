# AGENTS.md (Flutter)
Stack: Flutter 3.50 · Dart 3.14 · Riverpod · go_router · feature-first (`lib/features/<f>/{data,domain,presentation}`)
Commands: `flutter pub get` · `dart format .` · `flutter analyze` · `flutter test` · `flutter build apk --debug`
Rules: no business logic in widgets; `const` where possible; no hard-coded sizes, use breakpoints (`LayoutBuilder`/window size classes) so foldables and tablets work; config via `--dart-define-from-file`, no secrets in the app; run `flutter analyze` before saying done.
Skills to use: mobile-discover, then mobile-feature; flutter-state/routing/networking/persistence/auth/forms/theming/adaptive/a11y-i18n/animation/push, mobile-ui/data; dart-language, dart-async; mobile-test, mobile-perf, mobile-debug, mobile-security, mobile-review; mobile-native, android-native, ios-native; mobile-release, mobile-ci-cd, mobile-observability; flutter-upgrade, flutter-web-desktop, dart-cli-server.
