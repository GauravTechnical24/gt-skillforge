# Dark mode, dynamic color and system chrome

Read when: adding theme switching, persisting the choice, supporting Material You dynamic color, fixing contrast, or styling status/navigation bars (edge-to-edge).
Targets: Flutter 3.50, dynamic_color (verify version), shared_preferences async API (verify), Android 15+ edge-to-edge, iOS 27.

## Theme mode provider (persisted)

```dart
@Riverpod(keepAlive: true)
class ThemeModeController extends _$ThemeModeController {
  static const _key = 'theme_mode';
  @override
  ThemeMode build() {
    final saved = ref.watch(settingsRepoProvider).readString(_key);       // loaded in bootstrap before runApp
    return ThemeMode.values.asNameMap()[saved] ?? ThemeMode.system;
  }
  Future<void> set(ThemeMode m) async {
    state = m;
    await ref.read(settingsRepoProvider).writeString(_key, m.name);
  }
}

MaterialApp.router(
  themeMode: ref.watch(themeModeControllerProvider),
  theme: AppTheme.light(), darkTheme: AppTheme.dark(), ...
)
```
Load preferences in bootstrap so the first frame is already correct (avoid light flash). UI: `SegmentedButton<ThemeMode>` with System/Light/Dark.

## Dynamic color

```dart
DynamicColorBuilder(builder: (lightDynamic, darkDynamic) {
  final light = lightDynamic?.harmonized() ?? ColorScheme.fromSeed(seedColor: AppTheme.seed);
  final dark = darkDynamic?.harmonized() ?? ColorScheme.fromSeed(seedColor: AppTheme.seed, brightness: Brightness.dark);
  return MaterialApp.router(theme: AppTheme.light(light), darkTheme: AppTheme.dark(dark), ...);
});
```
- Available on Android 12+; elsewhere builder gets `null` → brand scheme.
- Make it a user option ("Use wallpaper colors"), default per brand needs; strong brands often keep static colors.
- Do not rebuild `ThemeData` per frame; keep builder at the app root only.
- Harmonize semantic colors (success/warning) so they sit with the dynamic palette.

## Contrast and states

| Check | Threshold |
|---|---|
| Body text vs background | ≥4.5:1 |
| Large text (≥18pt or 14pt bold), icons, borders | ≥3:1 |
| Disabled | exempt but keep recognizable |
| Focus ring | ≥3:1 vs adjacent |
Support high-contrast: `MediaQuery.highContrastOf(context)` → use a `ColorScheme.fromSeed(contrastLevel: 1.0)` variant (verify parameter) or stronger outlines. Do not rely on opacity-only disabled states over images.

## System UI overlay and edge-to-edge

```dart
void main() {
  WidgetsFlutterBinding.ensureInitialized();
  SystemChrome.setEnabledSystemUIMode(SystemUiMode.edgeToEdge);
  runApp(...);
}
// per-screen icon brightness following theme
AnnotatedRegion<SystemUiOverlayStyle>(
  value: (isDark ? SystemUiOverlayStyle.light : SystemUiOverlayStyle.dark)
      .copyWith(statusBarColor: Colors.transparent, systemNavigationBarColor: Colors.transparent,
                systemNavigationBarContrastEnforced: false),
  child: ...);
```
`AppBar` sets overlay automatically from its `systemOverlayStyle`/theme; custom full-bleed screens need the region. Always pad content with `SafeArea` or `MediaQuery.paddingOf`. Android 15+ enforces edge-to-edge for targetSdk 35+, so bottom bars need inset padding; `Scaffold` handles it for `bottomNavigationBar`.

## Images and illustrations in dark mode

Provide dark variants (or tint with `colorFilter`); use `Image` with `color: cs.onSurface` only for monochrome icons; avoid pure white backgrounds in PNGs (transparent). Maps/webviews need their own dark styling.

## Per-section theming

`Theme(data: Theme.of(context).copyWith(colorScheme: cs.copyWith(...)), child: ...)` for banners/promo areas; `Theme.of(context)` below picks it up. For an inverted surface use `cs.inverseSurface` and `onInverseSurface`.

## Platform-aware

```dart
final isIOS = Theme.of(context).platform == TargetPlatform.iOS;
```
Use for haptics, scroll physics (`ScrollConfiguration`), dialog style. Do not fork whole screens; keep tokens identical. Desktop/web: hover/focus states (`visualDensity: VisualDensity.adaptivePlatformDensity`).

## Testing

```dart
for (final mode in [Brightness.light, Brightness.dark]) {
  testWidgets('home golden $mode', (t) async {
    t.platformDispatcher.platformBrightnessTestValue = mode;
    addTearDown(t.platformDispatcher.clearAllTestValues);
    await pumpApp(t, const HomeScreen());
    await expectLater(find.byType(HomeScreen), matchesGoldenFile('goldens/home_${mode.name}.png'));
  });
}
```
Also run with `t.platformDispatcher.textScaleFactorTestValue = 2.0` (verify API name) and with accessibility guidelines.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Light flash at startup in dark mode | prefs loaded after first frame | await in bootstrap |
| Status bar icons invisible | overlay not following theme | `AnnotatedRegion`/AppBar style |
| Dynamic scheme looks off-brand | no harmonization / low chroma wallpaper | harmonize, or toggle off |
| Text unreadable on tonal surfaces | wrong `on*` pairing | use paired roles |
| Theme resets on rebuild | `ThemeData` created in widget build every time with new extensions | factory + cache, or ensure `==` stable |
| iOS bar style wrong | `systemOverlayStyle` ignored for Cupertino | set `CupertinoThemeData(brightness:)` / region |

## Checklist

- [ ] Light, dark, system verified; mode persisted and applied pre-first-frame
- [ ] Contrast checked in both modes and high-contrast
- [ ] Edge-to-edge insets correct on gesture and 3-button nav
- [ ] Dynamic color optional with fallback
- [ ] Goldens in both brightness modes and large text
