# AGENTS.md (Flutter)
Stack: Flutter 3.50 · Dart 3.14 · Riverpod · go_router · feature-first (`lib/features/<f>/{data,domain,presentation}`)
Commands: `flutter pub get` · `dart format .` · `flutter analyze` · `flutter test` · `flutter build apk --debug`
Rules: no business logic in widgets; `const` where possible; no hard-coded sizes, use breakpoints (`LayoutBuilder`/window size classes) so foldables and tablets work; secrets via `--dart-define`, never in source; run `flutter analyze` before saying done.
Skills to use: mobile-discover first, then mobile-feature; mobile-ui, mobile-data, mobile-test, mobile-release as needed.
