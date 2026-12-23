---
name: android-compose
description: Use for Jetpack Compose UI on Android: state, Material 3, adaptive layouts for phones, tablets and foldables, previews, accessibility, performance.
---

# Jetpack Compose

- One immutable `UiState` per screen from a `ViewModel`; collect with `collectAsStateWithLifecycle()`. Hoist state; composables take state + lambdas (stateless, previewable).
- Side effects only in `LaunchedEffect` / `DisposableEffect` / `rememberCoroutineScope` event handlers; never in composition.
- Lists: `LazyColumn`/`LazyGrid` with stable `key` and `contentType`; no nested scrollables with unbounded height.
- Recomposition: stable/immutable params, `remember` expensive work, `derivedStateOf` for derived reads, defer state reads (`Modifier.offset { }`, lambda modifiers) when animating. Measure before tuning (Layout Inspector, recomposition counts, Macrobenchmark).
- Theming: Material 3 `MaterialTheme` tokens only (color scheme, typography, shapes); dynamic color on Android 12+; no hard-coded colors or sp/dp in screens.
- Adaptive: derive layout from window size class (`currentWindowAdaptiveInfo()`), use `NavigationSuiteScaffold`, `ListDetailPaneScaffold`/`SupportingPaneScaffold`; no orientation or resizability locks (ignored at ≥600dp on targetSdk 37).
- Edge-to-edge: handle `WindowInsets` (`safeDrawing`, `imePadding`).
- Accessibility: `contentDescription`/`semantics`, 48dp touch targets, 200% font scale, TalkBack order, `Modifier.clearAndSetSemantics` sparingly.
- Test with `createComposeRule()`; screenshot-test key states.

Versions and Android 17 changes: `references/versions.md`. For ViewModel/Hilt/Room/DataStore see `android-architecture`; for build config see `android-gradle`.
