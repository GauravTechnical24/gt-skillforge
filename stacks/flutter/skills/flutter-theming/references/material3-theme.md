# Material 3 theme setup

Read when: creating or restructuring `ThemeData`, tuning colors/typography/shapes/component themes, or migrating imports for Flutter 3.50.
Targets: Flutter 3.50, `material_ui` (verify library path and package version via `flutter pub add material_ui`), Material 3.

## 3.50 migration (bundled Material → material_ui)

```
flutter pub add material_ui cupertino_ui
dart fix --apply --code=migrate_design_widgets
```
- Imports change from `package:flutter/material.dart` to the `material_ui` library (verify name), Cupertino likewise.
- A compatibility bridge (`MaterialUiCompatibilityBridge`, per the migration guide) exists for mixed setups; read https://docs.flutter.dev/release/breaking-changes/material-ui-and-cupertino-ui before large migrations.
- Third-party widget packages must also be on `material_ui`-compatible releases; check each package's changelog.
- Check `flutter analyze` for `deprecated_member_use` after migrating; fix in one commit separate from visual changes.

## Theme factory

```dart
abstract final class AppTheme {
  static const seed = Color(0xFF3F51B5);                      // brand seed (example)

  static ThemeData light([ColorScheme? dynamic]) => _build(dynamic ?? ColorScheme.fromSeed(seedColor: seed));
  static ThemeData dark([ColorScheme? dynamic]) =>
      _build(dynamic ?? ColorScheme.fromSeed(seedColor: seed, brightness: Brightness.dark));

  static ThemeData _build(ColorScheme cs) {
    final text = _textTheme(cs);
    return ThemeData(
      useMaterial3: true,
      colorScheme: cs,
      textTheme: text,
      scaffoldBackgroundColor: cs.surface,
      visualDensity: VisualDensity.standard,
      appBarTheme: AppBarTheme(centerTitle: false, backgroundColor: cs.surface, scrolledUnderElevation: 2),
      cardTheme: CardThemeData(elevation: 0, color: cs.surfaceContainerLow,
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16))),
      dialogTheme: DialogThemeData(shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(28))),
      inputDecorationTheme: InputDecorationTheme(
        filled: true, fillColor: cs.surfaceContainerHighest,
        border: OutlineInputBorder(borderRadius: BorderRadius.circular(12), borderSide: BorderSide.none),
        focusedBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(12), borderSide: BorderSide(color: cs.primary, width: 2)),
        errorBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(12), borderSide: BorderSide(color: cs.error)),
      ),
      filledButtonTheme: FilledButtonThemeData(style: FilledButton.styleFrom(minimumSize: const Size(64, 48))),
      outlinedButtonTheme: OutlinedButtonThemeData(style: OutlinedButton.styleFrom(minimumSize: const Size(64, 48))),
      navigationBarTheme: NavigationBarThemeData(labelBehavior: NavigationDestinationLabelBehavior.alwaysShow),
      pageTransitionsTheme: const PageTransitionsTheme(builders: {
        TargetPlatform.android: PredictiveBackPageTransitionsBuilder(),
        TargetPlatform.iOS: CupertinoPageTransitionsBuilder(),
      }),
      extensions: [AppTokens.standard(cs)],
    );
  }
}
```
Names `CardThemeData`, `DialogThemeData`, `TabBarThemeData` are the current theme-data classes (older `CardTheme` as a ThemeData argument is removed/deprecated: verify with analyzer).

## ColorScheme notes

| Need | Do |
|---|---|
| More/less vivid from seed | `dynamicSchemeVariant: DynamicSchemeVariant.tonalSpot / vibrant / fidelity / content / monochrome` |
| Force exact brand primary | `ColorScheme.fromSeed(...).copyWith(primary: brand, onPrimary: Colors.white)`: re-check contrast |
| Surface layers | `surfaceContainerLowest … Highest`, `surfaceTint` rarely |
| Error/success | `error` from scheme; success/warning via `ThemeExtension` + `harmonized()` |
| Text on colored bg | always the matching `onX` role |
Check contrast with `ThemeData.estimateBrightnessForColor` and a contrast helper; test with `meetsGuideline(textContrastGuideline)`.

## Typography

```dart
TextTheme _textTheme(ColorScheme cs) {
  final base = Typography.material2021(platform: defaultTargetPlatform).black;   // or white for dark; verify
  return base.apply(fontFamily: 'Inter', bodyColor: cs.onSurface, displayColor: cs.onSurface)
      .copyWith(labelLarge: const TextStyle(fontWeight: FontWeight.w600));
}
```
Simpler: `ThemeData(fontFamily: 'Inter')` then `textTheme: Theme.of(ctx).textTheme.copyWith(...)` at use sites sparingly. Use roles (`titleLarge`, `bodyMedium`, `labelLarge`), not sizes. Pubspec fonts:
```yaml
flutter:
  fonts:
    - family: Inter
      fonts:
        - asset: assets/fonts/Inter-Regular.ttf
        - asset: assets/fonts/Inter-SemiBold.ttf
          weight: 600
```
`google_fonts`: bundle fonts as assets and set `GoogleFonts.config.allowRuntimeFetching = false` for production (verify option name).

## Shape, elevation, state layers

M3 uses tonal elevation: prefer `surfaceContainer*` over shadows. Shapes via `shape` in component themes; use a radius scale from tokens. State layers (hover/focus/pressed) come from `WidgetStateProperty`:
```dart
style: ButtonStyle(overlayColor: WidgetStateProperty.resolveWith((s) =>
    s.contains(WidgetState.pressed) ? cs.primary.withValues(alpha: .12) : null))
```

## Using the theme

```dart
final cs = Theme.of(context).colorScheme;       // or ColorScheme.of(context)
final tt = Theme.of(context).textTheme;
Text(title, style: tt.titleMedium?.copyWith(color: cs.onSurfaceVariant));
```
Use `Theme.of(context).copyWith` / `Theme(data:, child:)` for a locally different section (e.g. an inverted banner), not for per-widget color hacks.

## Cupertino and adaptive

`Switch.adaptive`, `CircularProgressIndicator.adaptive`, `showAdaptiveDialog`, `Slider.adaptive`. For fully native iOS look use `CupertinoApp`/`CupertinoTheme` per platform branch at the root (`defaultTargetPlatform`), but maintain one set of tokens. Do not hard-fork screens per platform without need.

## Material 3 Expressive

Newer M3 Expressive components/motion may be available in `material_ui` releases: check its changelog and the Flutter issue tracker before adopting; treat as (verify). Keep tokens abstract so a visual refresh is a theme change.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Colors look washed after seed change | fromSeed tonal mapping | tune `dynamicSchemeVariant` or set explicit roles |
| Deprecated `withOpacity`/`background` warnings | API drift | `withValues(alpha:)`, `surface` |
| `CardTheme` type error | now `CardThemeData` in ThemeData | rename |
| Text ignores theme font | explicit `TextStyle(fontFamily:)` | remove, use theme |
| Dark theme unreadable | hard-coded `Colors.white/black` | use `onSurface` roles |
| Widget unaffected by theme change | cached `static final` style | build styles from `Theme.of(context)` |
| Imports break after 3.50 | still on bundled library | run migrate fix |

## Checklist

- [ ] Theme built in one place; light/dark share factory
- [ ] Zero hard-coded colors/text sizes in features (grep `Color(0x`, `fontSize:`)
- [ ] Contrast verified both modes
- [ ] No deprecated roles/APIs (`flutter analyze` clean)
- [ ] Goldens for light/dark/large text on key screens
