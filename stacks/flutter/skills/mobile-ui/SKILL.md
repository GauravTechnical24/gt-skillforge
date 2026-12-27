---
name: mobile-ui
description: Use for screens, components, theming, accessibility and adaptive layouts including foldables, tablets, resizable windows and multi-window.
---

# UI, Accessibility, Adaptive/Foldable

## Build order

1. Match the design or the existing design system; reuse components; theme tokens only (no hard-coded colors, text styles, spacing).
2. Cover all states: loading (skeleton), empty, error with retry, offline, success, disabled, pending.
3. Adaptive layout by **window size**, not device type or orientation.
4. Accessibility, then localization, then polish.

## Window size classes (width)

compact <600dp · medium 600-839 · expanded 840-1199 · large 1200-1599 · extra-large ≥1600 (Android `androidx.window` 1.5; Material guidance).

| Class | Navigation | Content |
|---|---|---|
| compact | bottom bar | single pane, drill-down |
| medium | rail | list + detail optional |
| expanded+ | rail or drawer | list-detail, supporting pane, max content width |

## Foldables

- Never lock orientation or resizability; Android 17 (targetSdk 37) ignores such locks at ≥600dp.
- Handle fold, unfold, resize and posture changes without losing state or restarting flows. Save state (scroll, input, selection) in state holders, not in widgets.
- Tabletop/book posture: split content around the hinge; never place interactive controls or text across the fold/occlusion area.
- Flutter: `MediaQuery.sizeOf(context)` / `LayoutBuilder`, `MediaQuery.displayFeaturesOf` + `DisplayFeatureSubScreen`; constrain content width; avoid `MediaQuery.of(context)` for rebuild scope. Android Compose: `currentWindowAdaptiveInfo()`, `NavigationSuiteScaffold`, `ListDetailPaneScaffold`, `WindowInfoTracker`. iOS: size classes, `NavigationSplitView`, adapt to window resize; foldable iPhone support is unconfirmed, so code for size classes and safe areas only.
- Test: phone, small tablet, large tablet, foldable (folded/unfolded/half-open), split-screen and free-form window, landscape, 200% font.

## Accessibility (non-negotiable)

Labels/semantics on every interactive and image element; touch targets ≥48dp (Android) / 44pt (iOS); contrast ≥4.5:1 text; text scales to 200% without clipping; no color-only meaning; focus order and keyboard/TalkBack/VoiceOver traversal; announce async state changes; respect reduce motion.

## Rules

- No fixed widths/heights for text containers; prefer `Flexible`, `Expanded`, constraints; no overflow stripes.
- `const` constructors; keep `build` pure and small; extract widgets, not helper methods returning widgets.
- Safe areas and keyboard insets everywhere; edge-to-edge on Android 15+.
- Material in Flutter 3.50+: bundled Material/Cupertino is deprecated in favor of `material_ui` / `cupertino_ui`; check the project's `pubspec.yaml` before adding imports (`dart fix --apply --code=migrate_design_widgets`).

Flutter specifics: flutter-adaptive (layout, panes, hinge), flutter-theming (tokens), flutter-a11y-i18n, flutter-animation, flutter-forms.

## References

| File | Read when |
|---|---|
| `references/foldables-and-adaptive.md` | cross-platform foldable guidance with Flutter, Compose and SwiftUI code |
| `references/components-and-states.md` | screen states, lists, dialogs, sheets, feedback, search/filter components |
| `references/ui-review-checklist.md` | reviewing a screen or release: 12-point pass, platform conventions, QA matrix |
