# Foldable and large-screen UI/UX (cross-platform)

Read when: you need cross-platform foldable/large-screen guidance or Compose/SwiftUI equivalents. Flutter-only detail: see the adaptive skill.

Summary below.

### Why it is mandatory now

- **Android 17, targetSdk 37:** on screens with smallest width ≥ 600dp, the system **ignores** `screenOrientation`, `setRequestedOrientation()`, `resizeableActivity` and aspect-ratio limits. Games are exempt. Flutter's `SystemChrome.setPreferredOrientations` is ignored there too. No opt-out. (Verified: Android and Flutter docs.)
- **Play will require API 37 for new apps and updates by August 2027** (stated in Android's resizability blog post).
- **Apple:** iOS 27 pushes app resizability and Apple's guidance for a foldable iPhone (called "iPhone Duo" in the InfoQ report of Sept 24, 2026; not confirmed as shipped). Apple says use Xcode 27.1, drop fixed screen bounds, use size classes, and query fold/camera regions with `reservedRegions(...)`. Treat hardware details as unverified; the layout rules are the same as for iPad multitasking.

### Window size classes (use these, not device types)

| Class | Width |
|---|---|
| Compact | < 600dp |
| Medium | 600–839dp |
| Expanded | 840–1199dp |
| Large | 1200–1599dp (WindowManager 1.5, opt in with `BREAKPOINTS_V2`) |
| Extra-large | ≥ 1600dp |

Also classify height (compact < 480, medium 480–899, expanded ≥ 900). Fold states change the window size at runtime, so layout must react live.

### Foldable postures

| Posture | What it means | UI response |
|---|---|---|
| Folded (outer screen) | small phone | compact layout |
| Flat / unfolded | tablet-like | two-pane list-detail, navigation rail |
| Half-open "tabletop" | bottom half flat, top half angled | media/video top, controls bottom |
| Half-open "book" | vertical hinge | two panes either side of the fold; never put a control or text across the hinge |

### Core patterns

1. **List-detail (canonical):** compact shows list, tap pushes detail; medium+ shows both side by side.
2. **Supporting pane:** main content plus a secondary pane (filters, comments).
3. **Navigation adapts:** bottom bar (compact) → rail (medium) → permanent drawer (large+).
4. **Content max width:** cap line length and form width (about 600–840dp) so UI does not stretch.
5. **Grid instead of stretched list:** `GridView` with `SliverGridDelegateWithMaxCrossAxisExtent`.
6. **Continuity:** keep scroll position, form text, selected item and navigation stack across fold/unfold (state survives config change).
7. **No orientation locking.** A locked app letterboxes when unfolded (Flutter docs).
8. **Input:** touch, keyboard, mouse, stylus. Hover, focus rings, shortcuts, drag and drop.
9. **Camera:** do not assume portrait or full-screen; use window metrics and let the preview resize.
10. **Ergonomics:** primary actions reachable on a big inner screen (bottom/side), not only top corners.

### Flutter implementation

```dart
enum WindowClass { compact, medium, expanded, large, extraLarge }

WindowClass windowClassOf(BuildContext context) {
  final w = MediaQuery.sizeOf(context).width;     // preferred: rebuilds only on size change
  if (w < 600) return WindowClass.compact;
  if (w < 840) return WindowClass.medium;
  if (w < 1200) return WindowClass.expanded;
  if (w < 1600) return WindowClass.large;
  return WindowClass.extraLarge;
}

class AdaptiveShell extends StatelessWidget {
  const AdaptiveShell({super.key, required this.destinations, required this.index,
      required this.onSelect, required this.body});
  final List<Destination> destinations;
  final int index;
  final ValueChanged<int> onSelect;
  final Widget body;

  @override
  Widget build(BuildContext context) {
    final cls = windowClassOf(context);
    if (cls == WindowClass.compact) {
      return Scaffold(
        body: body,
        bottomNavigationBar: NavigationBar(
          selectedIndex: index,
          onDestinationSelected: onSelect,
          destinations: [for (final d in destinations)
            NavigationDestination(icon: Icon(d.icon), label: d.label)],
        ),
      );
    }
    return Scaffold(
      body: Row(children: [
        NavigationRail(
          selectedIndex: index,
          onDestinationSelected: onSelect,
          extended: cls.index >= WindowClass.large.index,
          destinations: [for (final d in destinations)
            NavigationRailDestination(icon: Icon(d.icon), label: Text(d.label))],
        ),
        const VerticalDivider(width: 1),
        Expanded(child: body),
      ]),
    );
  }
}
```
(`Destination` is a small data class you define with `icon` and `label`. Imports come from `material_ui` in a 3.50 project.)

List-detail:

```dart
LayoutBuilder(builder: (context, c) {
  final twoPane = c.maxWidth >= 840;
  if (!twoPane) return selected == null ? ItemList(onTap: select) : ItemDetail(selected!);
  return Row(children: [
    SizedBox(width: 360, child: ItemList(onTap: select)),
    const VerticalDivider(width: 1),
    Expanded(child: selected == null ? const EmptyDetail() : ItemDetail(selected!)),
  ]);
});
```

Rules:
- `MediaQuery.sizeOf(context)` for the whole window, `LayoutBuilder` for a widget's own space.
- Keep selection state in a provider (Riverpod) so it survives rebuilds when the window size changes.
- Do not call `SystemChrome.setPreferredOrientations` for phones-and-tablets apps.
- Avoid `Platform.isAndroid` style branching for layout; branch on width.
- If you must know the physical screen, use `View.of(context).display` (Flutter's one sanctioned case, e.g. unfolded-letterbox cases).
- Hinge: read `MediaQuery.displayFeaturesOf(context)` if you need to avoid the fold (verify the API name against the Flutter version you use); otherwise keep two panes with a natural gutter at the split.
- Test with the Android Studio "Resizable" and "Pixel Fold" emulators, desktop window resizing, and iPad simulators with Split View and Stage Manager.

### Android Compose implementation (native)

```kotlin
val adaptiveInfo = currentWindowAdaptiveInfo(supportLargeAndXLargeWidth = true)
NavigationSuiteScaffold(
    navigationSuiteItems = { /* items */ },
    // layoutType switches bar / rail / drawer automatically from window size
) {
    ListDetailPaneScaffold(
        directive = calculatePaneScaffoldDirective(adaptiveInfo),
        value = navigator.scaffoldValue,
        listPane = { /* ... */ },
        detailPane = { /* ... */ },
    )
}
```
- Collect posture via `WindowInfoTracker` (`FoldingFeature`: `state` FLAT/HALF_OPENED, `orientation`, `isSeparating`, `occlusionType`).
- Tabletop = `HALF_OPENED` + horizontal fold; book = `HALF_OPENED` + vertical fold.
- Declare no fixed orientation or `resizeableActivity=false`; handle config changes without losing state (ViewModel plus `rememberSaveable`).
- Tooling: Compose UI Check, `DeviceConfigurationOverride` in tests, Pixel Fold and Pixel Tablet emulators.
- Cap widths: `Modifier.widthIn(max = ...)`; make short windows scrollable.

### iOS / SwiftUI implementation

- Layout from `horizontalSizeClass`/`verticalSizeClass` and container geometry (`GeometryReader`, `ViewThatFits`, `NavigationSplitView`), never `UIScreen.main.bounds`, `userInterfaceIdiom` or orientation.
- `NavigationSplitView` gives list-detail and collapses automatically on compact width.
- Use standard toolbars/tab bars; they may move to the side in some poses (Apple foldable guidance).
- Fold and camera regions: SwiftUI `reservedRegions(kind:options:layoutDirectionBehavior:)`, UIKit `reservedRegions(kind:options:)` (per the InfoQ summary; verify in Apple docs).
- Test iPad multitasking sizes (Split View, Slide Over, Stage Manager) as the proxy for any resizable iPhone.

### Foldable QA checklist

- [ ] Fold and unfold while on every main screen: no state lost, no crash, no relayout flash.
- [ ] Rotate in each state; resize window in multi-window/desktop mode.
- [ ] No content across the hinge; tap targets not under the crease.
- [ ] Two-pane at ≥ 840dp, single pane below; nav rail vs bottom bar correct.
- [ ] Content not stretched (max widths) and not clipped at 320dp or short heights.
- [ ] Tabletop posture handled for video/camera/call screens.
- [ ] Keyboard, mouse, stylus work; focus order sensible.
- [ ] Dark mode, large text, RTL in both pane layouts.
- [ ] Drag-and-drop between panes/apps where it makes sense.
- [ ] Screenshots captured for Play large-screen listing.
