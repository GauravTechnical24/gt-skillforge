# Known breaking changes (Flutter 3.x / Dart 3.x) and fixes

Read when: upgrading an older project and seeing deprecation warnings or compile errors, or deciding what to modernise.
Targets: changes from Flutter 3.7 to 3.50. Entries from 3.38 onward come from this repo's checked version notes; older entries are from memory of official breaking-change pages and marked (verify): confirm on docs.flutter.dev/release/breaking-changes before acting.

## Recent (verified in this repo's notes)

| Version | Change | Fix |
|---|---|---|
| 3.50 / Dart 3.14 | bundled Material/Cupertino deprecated for `material_ui`/`cupertino_ui` | add packages, `dart fix --apply --code=migrate_design_widgets` |
| 3.50 | Android: AGP ≥ 9.1.1, Gradle ≥ 9.3.1, KGP ≥ 2.4.10 (if applied), JDK 17; AGP 10+ rejected | update Gradle files, plugins |
| 3.50 | native interop (FFIgen/JNIgen) stable; `dart migrate` helper in Dart 3.14 | none; read scope before use |
| 3.50 | web: `--web-content-hash`, `--no-deprecated-js-interop` | adopt; replace `dart:html`/`package:js` |
| 3.47 | iOS min 15, macOS min 12; Impeller default on desktop; `material_ui`/`cupertino_ui` introduced | raise deployment targets |
| 3.44 | SwiftPM default for iOS/macOS; Hybrid Composition++ opt-in | migrate plugins; test platform views |
| 3.41 | UIScene lifecycle default | migrate AppDelegate/SceneDelegate |
| 3.38 / Dart 3.10 | dot shorthands; iOS 26 / Xcode 26 support | raise `sdk:` floor to use shorthands |

## Older, commonly hit (verify each)

| Area | Change | Fix |
|---|---|---|
| Android back | `WillPopScope` deprecated (3.12) | `PopScope(canPop:, onPopInvokedWithResult:)` (the older `onPopInvoked` itself later deprecated) |
| Text scaling | `textScaleFactor` → `TextScaler` (3.16) | `MediaQuery.textScalerOf(context)`, `TextScaler.linear(x)` |
| Material 3 | `useMaterial3` default true (3.16); `ColorScheme.background/onBackground/surfaceVariant` deprecated (3.22) | use `surface`, `onSurface`, `surfaceContainer*` |
| Theme data | `CardTheme`→`CardThemeData`, `DialogTheme`→`DialogThemeData`, `TabBarTheme`→`TabBarThemeData` (3.27+) | rename in `ThemeData(...)` |
| States | `MaterialState*` → `WidgetState*` (3.22) | `dart fix --apply` |
| Colors | `Color.withOpacity` → `withValues(alpha:)`; `.value/.red/...` deprecated for float components `.r/.g/.b/.a` (3.27) | `withValues`, `toARGB32()` |
| Buttons | `ButtonBar` deprecated; `RawKeyboard*` → `HardwareKeyboard`/`KeyEvent` (3.18-3.19) | `OverflowBar`, `KeyboardListener` |
| Radio | `Radio.groupValue/onChanged` → `RadioGroup` ancestor (3.32) | wrap with `RadioGroup` |
| Slivers/PageView | misc `SliverAppBar` color params; `Scrollbar` changes | read notes |
| Clipboard/Share | `Share` → `SharePlus` (plugin) | package migration |
| Navigator | `Navigator 2.0` custom code → go_router/`Router` | see routing skill |
| Platform | `dart:html`, `dart:js`, `package:js` deprecated for `package:web` + `dart:js_interop` (Dart 3.3+) | rewrite web interop |
| Dart 3.0 | null safety mandatory; old `<3.0` constraints fail; `dart:io` changes | upgrade packages |
| Dart 3.7 | formatter style changed (tall style) | `dart format .` once, commit alone |
| Dart 3.7 | wildcard `_` non-binding | fix code that read `_` |
| Impeller | iOS default (3.10), Skia gone on iOS; Android default later | verify rendering; no SkSL warm-up |
| Web | HTML renderer removed; CanvasKit/skwasm only | test both |
| Android | AGP 8 requires `namespace` in module `build.gradle`; Java 17; `kotlin-android` plugin removal under AGP 9 | per-plugin updates |
| iOS | `NSLocationAlwaysUsageDescription` etc. keys, privacy manifests required (2024-25) | add manifests |

## Ecosystem majors seen in this repo's notes

| Package | Change |
|---|---|
| Riverpod 2 → 3 | legacy providers moved to `legacy.dart`, `Ref` unified, `ref.mounted`, automatic retry (verify) |
| go_router → 18 | requires newer Flutter, observer/redirect behaviour changes; check changelog |
| freezed 2 → 3 | model classes need `abstract`/`sealed` modifiers; `map/when` removed in favour of `switch` (verify) |
| google_sign_in 6 → 7 | API redesign (verify) |
| flutter_local_notifications | init signature changes (verify) |

## Finding impact quickly

```bash
flutter analyze | grep -E "deprecated_member_use|undefined_" | sort | uniq -c | sort -rn | head -30
dart fix --dry-run | head -60
grep -R "WillPopScope\|textScaleFactor\|MaterialState\|withOpacity\|dart:html" lib | cut -d: -f1 | sort | uniq -c
```
Use the analyzer's deprecation messages as the source of truth: each names the replacement.

## Strategy

1. Fix by `dart fix` where possible; it covers most renames.
2. For non-fixable, add a small compatibility helper (e.g. `extension ColorX on Color { Color alpha(double a) => withValues(alpha: a); }`) to localise the change.
3. Turn on `deprecated_member_use_from_same_package` and fail CI on new deprecations after cleanup.
4. Track removals: Flutter removes deprecated APIs after a documented period (usually ≥ 1 year); schedule cleanup before the next toolchain bump.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Colors look different after M3 | M3 defaults, surface tint | set `ColorScheme` explicitly; see theming skill |
| Golden mass failure after Dart 3.7 | formatter/engine text changes | regenerate separately |
| Android back gesture closes app | predictive back flag/`PopScope` semantic changes | review `PopScope` usage |
| `RadioListTile` assertions | API change | RadioGroup migration |
| Plugin breaks with new Dart | `dart:html` usage | upgrade plugin |

## Checklist

- [ ] Deprecations listed and grouped; `dart fix` applied
- [ ] Each (verify) item confirmed on the official breaking-changes page before relying on it
- [ ] CI fails on new deprecations after cleanup
