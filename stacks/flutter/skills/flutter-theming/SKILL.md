---
name: flutter-theming
description: Use for Flutter theming and design systems: Material 3 ColorScheme, typography, ThemeExtension tokens, dark mode, dynamic color, component themes, and migrating to material_ui in Flutter 3.50.
---

# Flutter Theming and Design System

Targets: Flutter 3.50 (bundled Material/Cupertino deprecated; `material_ui` / `cupertino_ui` are the replacements), Material 3 (default). Code uses `package:material_ui/material_ui.dart` (verify exact library path); older apps use `package:flutter/material.dart`.

## Quick rules

- One `ThemeData` factory per brightness in `core/design_system/`; screens read `Theme.of(context)` / extensions only. No `Color(0xFF...)`, `TextStyle(fontSize: ...)` or magic spacing in feature code.
- Build color from a seed or a brand `ColorScheme`: `ColorScheme.fromSeed(seedColor:, brightness:)`; override only roles brand requires. Do not use deprecated roles (`background`, `onBackground`, `surfaceVariant`): use `surface`, `onSurface`, `surfaceContainer*`, `onSurfaceVariant`.
- Custom tokens (spacing, radii, semantic colors like `success`, `warning`) go in `ThemeExtension<T>` with `copyWith` and `lerp`; access via `Theme.of(context).extension<AppTokens>()!` wrapped in a `context.tokens` getter.
- Spacing/radius/elevation are constants (4/8 grid), never computed from screen width.
- Component themes (`filledButtonTheme`, `inputDecorationTheme`, `cardTheme: CardThemeData(...)`, `dialogTheme: DialogThemeData(...)`, `appBarTheme`, `navigationBarTheme`) centralize look; widgets stay unstyled.
- Fonts: bundle in `pubspec.yaml` or `google_fonts` (cache; disable runtime fetching in prod builds for privacy/offline: bundle assets); set `fontFamily` once; use `textTheme.apply`.
- Dark mode: derive from same seed with `Brightness.dark`; verify contrast (≥4.5:1 body, 3:1 large/UI); `ThemeMode.system` default with user override persisted.
- Dynamic color (Android 12+ wallpaper): `dynamic_color` package, fall back to brand scheme; harmonize brand/semantic colors with `Color.harmonizeWith`/`.harmonized()`.
- Use `Color.withValues(alpha:)` (not `withOpacity`); `WidgetStateProperty` (not `MaterialStateProperty`).
- Respect `MediaQuery.textScalerOf`; never hard-code text container heights.
- Test with golden tests for light/dark and large text; one "theme gallery" screen (or Widget Previews) showing every token and component.
- Keep Cupertino look only where platform-native feel is required (`CupertinoApp` or adaptive widgets: `Switch.adaptive`, `showAdaptiveDialog`); do not mix themes randomly.
- Material 3 Expressive components: check the installed `material_ui` release notes before using; mark as (verify).

## Decision table

| Need | Use |
|---|---|
| Brand colors from one hex | `ColorScheme.fromSeed` + selective overrides |
| Exact brand palette from designer | explicit `ColorScheme(...)` all roles |
| App-specific semantic colors | `ThemeExtension` |
| White-label/multi-tenant | theme built from remote/flavor config; same factory |
| User-selectable accent | `Notifier<Color>` persisted; rebuild `ThemeData` |
| Platform-adaptive widgets | `.adaptive` constructors / `Theme.of(context).platform` |
| Design tokens from Figma | generate Dart constants (Style Dictionary / Tokens Studio), commit output |

## References

| File | Read when |
|---|---|
| `references/material3-theme.md` | building ThemeData, ColorScheme, typography, component themes, shapes, 3.50 material_ui migration |
| `references/design-tokens.md` | ThemeExtension tokens, spacing/radius scales, semantic colors, component library structure, gallery/previews, goldens |
| `references/dark-and-dynamic-color.md` | dark mode, theme mode persistence, dynamic color, contrast, per-platform adaptation, status/nav bar styling |
