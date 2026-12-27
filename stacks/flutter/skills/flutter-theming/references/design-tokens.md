# Design tokens and component library

Read when: defining spacing/radius/semantic-color tokens, building a reusable component library, white-labeling, or generating tokens from design tools.
Targets: Flutter 3.50, Dart 3.14 (primary constructors/dot shorthands are optional: verify project language version).

## Folder

```
lib/core/design_system/
  tokens/            spacing.dart radius.dart motion.dart app_tokens.dart
  theme/             app_theme.dart text_theme.dart
  components/        app_button.dart app_card.dart empty_state.dart error_view.dart skeleton.dart
  gallery/           component_gallery.dart   (debug-only route or Widget Previews)
```
Features import `core/design_system/design_system.dart` (barrel). Design system imports nothing from features.

## Scales

```dart
abstract final class Space {
  static const double xxs = 2, xs = 4, sm = 8, md = 12, lg = 16, xl = 24, xxl = 32, xxxl = 48;
  static const gapXs = SizedBox.square(dimension: xs);
  static const gapSm = SizedBox.square(dimension: sm);
  static const gapLg = SizedBox.square(dimension: lg);
}
abstract final class Radii {
  static const sm = BorderRadius.all(Radius.circular(8));
  static const md = BorderRadius.all(Radius.circular(12));
  static const lg = BorderRadius.all(Radius.circular(16));
  static const pill = BorderRadius.all(Radius.circular(999));
}
abstract final class Motion {
  static const fast = Duration(milliseconds: 120);
  static const normal = Duration(milliseconds: 250);
  static const slow = Duration(milliseconds: 400);
  static const curve = Curves.easeOutCubic;
}
```
Edge padding responsive by window class (not by arbitrary pixels): `final pad = switch (WindowClass.of(context)) { compact => 16.0, medium => 24.0, _ => 32.0 };` (see adaptive skill).

## ThemeExtension

```dart
@immutable
class AppTokens extends ThemeExtension<AppTokens> {
  const AppTokens({required this.success, required this.onSuccess, required this.warning, required this.onWarning, required this.cardGap});
  final Color success, onSuccess, warning, onWarning;
  final double cardGap;

  factory AppTokens.standard(ColorScheme cs) => AppTokens(
        success: const Color(0xFF2E7D32).harmonizeWith(cs.primary),
        onSuccess: Colors.white,
        warning: const Color(0xFFED6C02).harmonizeWith(cs.primary),
        onWarning: Colors.black,
        cardGap: Space.md);

  @override
  AppTokens copyWith({Color? success, Color? onSuccess, Color? warning, Color? onWarning, double? cardGap}) => AppTokens(
      success: success ?? this.success, onSuccess: onSuccess ?? this.onSuccess,
      warning: warning ?? this.warning, onWarning: onWarning ?? this.onWarning, cardGap: cardGap ?? this.cardGap);

  @override
  AppTokens lerp(AppTokens? other, double t) => other == null ? this : AppTokens(
      success: Color.lerp(success, other.success, t)!, onSuccess: Color.lerp(onSuccess, other.onSuccess, t)!,
      warning: Color.lerp(warning, other.warning, t)!, onWarning: Color.lerp(onWarning, other.onWarning, t)!,
      cardGap: lerpDouble(cardGap, other.cardGap, t)!);
}

extension ThemeX on BuildContext {
  ThemeData get theme => Theme.of(this);
  ColorScheme get colors => theme.colorScheme;
  TextTheme get text => theme.textTheme;
  AppTokens get tokens => theme.extension<AppTokens>()!;
}
```
`harmonizeWith` is from `dynamic_color`'s `Color` extension (or Flutter's core since 3.x: verify import). Provide dark-specific values via `AppTokens.standard(cs)` branching on `cs.brightness`.

## Components

| Component | Contract |
|---|---|
| `AppButton` (filled/tonal/outlined/text) | `label`, `onPressed` null = disabled, `loading` bool (disables, shows spinner, keeps width), `icon` optional |
| `EmptyState` | `icon`, `title`, `message`, optional `action` |
| `ErrorView` | takes a typed `Failure`, maps to message/icon, optional retry |
| `Skeleton` | shimmer-free pulse (respect reduce motion) |
| `AppScaffold` | adaptive nav, max content width, safe areas |
| `ResponsiveGrid` | `SliverGridDelegateWithMaxCrossAxisExtent` |
Rules: constructors `const`; only theme-derived styling; every interactive component has `Semantics`, min size 48dp, focus/hover state; no business logic; expose `key`.

```dart
class AppButton extends StatelessWidget {
  const AppButton({super.key, required this.label, required this.onPressed, this.loading = false});
  final String label; final VoidCallback? onPressed; final bool loading;
  @override
  Widget build(BuildContext context) => FilledButton(
        onPressed: loading ? null : onPressed,
        child: loading ? const SizedBox.square(dimension: 20, child: CircularProgressIndicator(strokeWidth: 2)) : Text(label),
      );
}
```
Prefer composition over mega-widgets with 20 booleans; use variants via named constructors.

## White-label / flavors

`AppBrand` config (seed color, font family, logo asset, name) supplied by flavor entrypoint (`main_acme.dart`) or provider override. Theme factory takes `AppBrand`. Assets per flavor via `flutter: assets:` + flavor-specific asset folders (`assets-for-flavors:` in pubspec: verify key) .

## Tokens from design tools

Export JSON (Tokens Studio / Figma variables) → Style Dictionary or a small Dart script in `tool/` generating `tokens.g.dart`. Commit generated output; CI check `dart run tool/gen_tokens.dart && git diff --exit-code`. Never hand-edit generated tokens.

## Gallery and previews

- Debug-only route `/gallery` listing each component × light/dark × text scale 1.0/2.0 × states.
- Flutter Widget Previews (stable since 3.47; verify annotation/CLI): annotate widgets with `@Preview(...)` and run the preview server, good for token review.
- Golden tests: `matchesGoldenFile` per component per brightness; fix font loading (`flutter_test_config.dart`) for stable output.

## Icons and assets

`Icons.*` / `Symbols` (material_symbols_icons) one set; SVG via `flutter_svg` with `colorFilter` from theme; raster `1x/2x/3x` or WebP; `precacheImage` for hero images. Declare asset folders, not files.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Null check error on `extension<AppTokens>()!` | extension missing in test theme | tests use `AppTheme.light()` |
| Tokens do not animate on theme switch | `lerp` returns this | implement lerp fully |
| Components inconsistent | styling per call site | push into component/theme |
| Design drift from Figma | manual copy | generated tokens + review gallery |
| Golden flakiness | platform font differences | load fonts, run goldens on one CI OS |

## Checklist

- [ ] Barrel export; features never import theme internals
- [ ] All spacing/radius/motion from tokens
- [ ] Components have semantics, disabled/loading/focus states
- [ ] Gallery or previews cover states and both modes
- [ ] Token generation reproducible in CI
