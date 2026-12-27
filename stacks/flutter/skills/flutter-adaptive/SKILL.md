---
name: flutter-adaptive
description: Use for responsive and adaptive Flutter layouts: window size classes, Flex/Wrap/Grid layouts, rail/bar navigation, list-detail panes, foldable hinge and posture, large screens, keyboard and mouse input.
---

# Flutter Adaptive and Foldable Layout

Targets: Flutter 3.50, Android 17 (targetSdk 37 ignores orientation/resize locks on screens ≥600dp), iOS 27 resizable windows. Window class breakpoints follow Material guidance (width: compact <600, medium 600–839, expanded 840–1199, large 1200–1599, extra-large ≥1600).

## Quick rules

- Decide layout from **available width** (`LayoutBuilder` constraints for local widgets, `MediaQuery.sizeOf(context)` for app shell), never from device model, platform or orientation.
- One `WindowClass` enum + one place that maps width → class. Layout code `switch`es on it.
- Use `MediaQuery.sizeOf/paddingOf/viewInsetsOf/orientationOf/textScalerOf` (aspect getters) instead of `MediaQuery.of` to avoid whole-tree rebuilds.
- Never lock orientation (`SystemChrome.setPreferredOrientations`) or set `resizeableActivity=false`; it is ignored ≥600dp at targetSdk 37 and fails Play large-screen quality checks.
- Constrain content: `Center(child: ConstrainedBox(constraints: BoxConstraints(maxWidth: 840)))` for reading/forms; grids with `SliverGridDelegateWithMaxCrossAxisExtent`.
- Navigation by class: compact `NavigationBar`, medium `NavigationRail`, expanded+ extended rail or permanent `NavigationDrawer`.
- List-detail on ≥ medium/expanded: both panes visible, selection in URL/state; compact pushes detail route. Same screens, different composition.
- Keep UI state (selection, scroll, text input) in providers/`PageStorageKey`/controllers owned above the layout switch so fold/unfold/resize does not lose it.
- Avoid `Expanded` inside unbounded axes, `IntrinsicHeight/Width` in lists, fixed pixel widths; use `Flexible`, `Wrap`, `FractionallySizedBox`, `AspectRatio`.
- Fold/hinge: read `MediaQuery.displayFeaturesOf(context)`; split panes along the feature bounds; never place controls/text under a hinge (`DisplayFeatureType.hinge` / `fold`, `occlusionType` verify).
- Foldable postures: tabletop (`state == postureHalfOpened`, horizontal fold) → content top, controls bottom; book (vertical fold) → two panes.
- Support keyboard/mouse/stylus: focus traversal, hover states, `Shortcuts`/`Actions`, scrollbars, right-click `ContextMenuRegion`.
- Test: phone, 7" tablet, 10" tablet, foldable (folded, unfolded, half-open), split-screen, free-form window resizing, landscape, 200% font, RTL.
- `OrientationBuilder` only for media/camera screens, not general layout.

## Decision table

| Situation | Use |
|---|---|
| Local widget adapts to parent | `LayoutBuilder` |
| App shell, nav type | `MediaQuery.sizeOf` → `WindowClass` |
| Many equal cards | `GridView`/`SliverGrid` with `maxCrossAxisExtent` |
| Wrapping chips/tags | `Wrap` |
| Two panes ≥ expanded | `Row` + `Flexible(flex)` or fixed list width (320–400) + `Expanded` detail |
| Hinge-aware split | `DisplayFeatureSubScreen` + custom split at `bounds` |
| Desktop/web parity | same code, add hover/focus/shortcuts |
| Pre-built scaffold | write own `AdaptiveScaffold`; `flutter_adaptive_scaffold` may be unmaintained (verify) |

## Commands

```
flutter run -d chrome --web-browser-flag="--window-size=900,700"   # quick resize testing
adb shell wm size 1840x2208 && adb shell wm density 420            # emulate foldable inner screen
adb shell wm size reset && adb shell wm density reset
```
Use Android Studio foldable/resizable emulators and DevTools layout explorer.

## References

| File | Read when |
|---|---|
| `references/window-size-classes.md` | implementing WindowClass, responsive padding/grids/typography, Flex pitfalls, shared layout helpers |
| `references/adaptive-navigation-and-panes.md` | AdaptiveScaffold with bar/rail/drawer, list-detail, supporting pane, routing + state for panes |
| `references/foldables-and-input.md` | hinge/posture handling, tabletop/book layouts, resizable windows, keyboard/mouse/stylus support, large-screen testing |
