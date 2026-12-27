# Adaptive and foldable layouts in Compose

Read when: building phone/tablet/foldable/desktop-window layouts, list-detail, navigation rails, posture handling. Targets androidx.window 1.5.x, Material 3 Adaptive 1.3.x, Compose Material3 1.5 (verify versions).

## Rules
- Branch on window size class, never on device type or orientation. Android 17 (targetSdk 37) ignores orientation/resizability/aspect-ratio locks on windows with smallest width >= 600dp (games exempt). Design for freely resizable windows.
- Width classes (dp): compact <600, medium 600-839, expanded 840-1199, large 1200-1599, extra-large >= 1600. Height: compact <480, medium 480-899, expanded >= 900.
- Android 12L+ multi-window, desktop windowing and foldable postures all flow through the same size-class API.
- Do not call `onConfigurationChanged` hacks; declare `android:configChanges` only for media/games and handle resize yourself.

## Dependencies (catalog)
```toml
androidx-adaptive = { module = "androidx.compose.material3.adaptive:adaptive" }
androidx-adaptive-layout = { module = "androidx.compose.material3.adaptive:adaptive-layout" }
androidx-adaptive-navigation = { module = "androidx.compose.material3.adaptive:adaptive-navigation" }
androidx-material3-adaptive-nav-suite = { module = "androidx.compose.material3:material3-adaptive-navigation-suite" }
androidx-window = { module = "androidx.window:window", version = "1.5.1" }
```
Adaptive artifacts version independently of the BOM (1.3.0 stable at 2026-12): pin `version.ref` explicitly (verify).

## Window info
```kotlin
val info = currentWindowAdaptiveInfo()
val wide = info.windowSizeClass.isWidthAtLeastBreakpoint(WindowSizeClass.WIDTH_DP_EXPANDED_LOWER_BOUND)
val tabletop = info.windowPosture.isTabletop           // folded, hinge horizontal
val folds = info.windowPosture.hingeList               // for hinge-aware layouts
```
(`WindowSizeClass.WIDTH_DP_*_LOWER_BOUND` and `isWidthAtLeastBreakpoint` exist in the window-core 1.4+ API; verify names against your resolved version.)

## Navigation chrome
```kotlin
NavigationSuiteScaffold(
    navigationSuiteItems = {
        destinations.forEach { d ->
            item(selected = d == current, onClick = { go(d) },
                 icon = { Icon(d.icon, null) }, label = { Text(d.label) })
        }
    }
) { content() }
```
Bar on compact, rail on medium+, drawer on expanded/large automatically. Override with `NavigationSuiteScaffoldDefaults.navigationSuiteType(adaptiveInfo)` only with reason.

## List-detail
```kotlin
val navigator = rememberListDetailPaneScaffoldNavigator<String>()
BackHandler(navigator.canNavigateBack()) { scope.launch { navigator.navigateBack() } }
ListDetailPaneScaffold(
    directive = navigator.scaffoldDirective,
    value = navigator.scaffoldValue,
    listPane = { AnimatedPane { ItemList(onClick = { id -> scope.launch { navigator.navigateTo(ListDetailPaneScaffoldRole.Detail, id) } }) } },
    detailPane = { AnimatedPane { navigator.currentDestination?.contentKey?.let { ItemDetail(it) } ?: EmptyDetail() } },
)
```
- On compact width only one pane shows; back navigates between panes. On expanded both show.
- Persist selected id in the ViewModel/`SavedStateHandle`, not only in the navigator, when it must survive process death.
- `SupportingPaneScaffold` for primary + supplementary (e.g. editor + comments). Three-pane: `ThreePaneScaffoldDirective` with custom `maxHorizontalPartitions`.

## Content that scales
| Need | Use |
|---|---|
| Reading width cap | `Modifier.widthIn(max = 840.dp)` centered |
| Grid that fills | `LazyVerticalGrid(GridCells.Adaptive(160.dp))` |
| Either/or composition | `BoxWithConstraints` (cheap, simple) or size class |
| Dialog vs full-screen | `AdaptiveDialog`-style: sheet on compact, dialog on wide |
| Two columns on wide | `Row` + `Modifier.weight`, single `LazyColumn` on compact |
| Hinge avoidance | `hingeList` bounds -> pad content; `TwoPane`-like split when `isSeparating` |

## Foldable posture
- Tabletop (`isTabletop`): put media/camera preview on top half, controls on bottom.
- Book posture: list on left, detail on right via list-detail scaffold.
- Keep state across fold/unfold: it is a configuration change (size). ViewModel + `rememberSaveable` handle it. Compose apps need no `android:configChanges` for size changes; Activity recreation is cheap if state is saved.
- Test: foldable/tablet/desktop AVDs, `adb shell wm size 1200x800` (reset `wm size reset`), resizable emulator, Android Studio "Resizable" device.

## Edge cases
- Input: keyboard/mouse hover, focus order, `Modifier.onKeyEvent` shortcuts, right-click via `onPointerEvent`/`combinedClickable(onLongClick)`; stylus where relevant.
- Display cutouts + edge-to-edge: `WindowInsets.safeDrawing` / `displayCutout` consumed once at scaffold level.
- Large screens quality tiers (Play): support all orientations, multi-window, keyboard; check "Large screen" tests in Play Console pre-launch.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Stretched single column on tablet | layout ignores width | `widthIn(max)` or list-detail |
| State lost on fold | locked config handling / non-saveable state | `rememberSaveable`, ViewModel, drop configChanges |
| Letterboxed app on tablet | `resizeableActivity=false` or locks (pre-37) | remove locks; test resizing |
| Back closes app from detail pane | no back handler on navigator | `BackHandler` / `ThreePaneScaffoldNavigator.navigateBack` |
| Rail overlaps gestures | insets not applied | scaffold `contentWindowInsets` |

## Checklist
- [ ] No `screenOrientation`/`resizeableActivity=false`
- [ ] Verified at compact, medium, expanded, 1600dp+
- [ ] Previews with `@PreviewScreenSizes`/`@PreviewFontScale`/`@PreviewDynamicColors`
- [ ] Back, selection and scroll preserved on resize
