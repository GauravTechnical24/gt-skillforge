# Foldables, resizable windows and input devices

Read when: handling hinge/fold/posture, tabletop and book layouts, free-form/split-screen windows, Android 17 resizability rules, or keyboard/mouse/stylus support in Flutter.
Targets: Flutter 3.50, Android 17 / API 37, iOS 27. Fold APIs in Flutter are limited to `MediaQuery.displayFeaturesOf` (verify current surface; third-party hinge packages are old).

## Platform facts

- Android 17 (targetSdk 37): on displays with smallest width ≥600dp the system ignores `screenOrientation`, `setRequestedOrientation`, `resizeableActivity=false` and aspect-ratio limits (games exempt). Flutter's `SystemChrome.setPreferredOrientations` is ignored there too.
- Play requires targetSdk 36 since 2026-08-31 (see stack versions); plan for 37 (verify date: Android's resizability notes mention August 2027 for new apps and updates).
- iOS 27: resizable app windows; do not assume fixed bounds; use size classes via Flutter's window size.
- Window size changes at runtime on fold/unfold: Flutter delivers new `MediaQuery` size without restarting the activity if you declare `configChanges` correctly (Flutter's default manifest does).

## Reading fold features

```dart
final features = MediaQuery.displayFeaturesOf(context);
DisplayFeature? fold;
for (final f in features) {
  if (f.type == DisplayFeatureType.fold || f.type == DisplayFeatureType.hinge) { fold = f; break; }
}
final isVertical = fold != null && fold.bounds.height > fold.bounds.width;   // vertical hinge → book
final isHalfOpen = fold?.state == DisplayFeatureState.postureHalfOpened;
final occludes = fold?.type == DisplayFeatureType.hinge;                      // physical gap vs. flexible fold line (verify semantics)
```
`bounds` are in logical pixels in window coordinates. `DisplayFeatureType.cutout` is a notch: handled by `SafeArea`.

## Two-pane around a vertical fold

```dart
class FoldAwareSplit extends StatelessWidget {
  const FoldAwareSplit({super.key, required this.start, required this.end});
  final Widget start, end;
  @override
  Widget build(BuildContext context) {
    final fold = _foldOf(context);
    if (fold == null || fold.bounds.height <= fold.bounds.width) {
      return Row(children: [Expanded(child: start), Expanded(child: end)]);       // regular two panes
    }
    final left = fold.bounds.left, right = fold.bounds.right;
    return Stack(children: [
      Positioned(left: 0, top: 0, bottom: 0, width: left, child: start),
      Positioned(left: right, top: 0, bottom: 0, right: 0, child: end),
    ]);
  }
}
```
Use `MediaQuery.sizeOf` width for the `Stack` bounds; each pane keeps its own `SafeArea`.

## Tabletop posture (horizontal fold, half-open)

```dart
if (isHalfOpen && fold != null && fold.bounds.width > fold.bounds.height) {
  final top = fold.bounds.top;
  return Column(children: [
    SizedBox(height: top, child: videoOrContent),                      // upper half
    SizedBox(height: fold.bounds.height),                              // keep fold area empty (hinge)
    Expanded(child: controls),                                         // lower half: controls
  ]);
}
```
Apply to video, camera preview, calls, music, games. Fallback to normal layout when state unknown.

## Rules for hinge/fold area

| Do | Don't |
|---|---|
| Place whole controls on one side | Span a button, slider thumb, or text line across a physical hinge |
| Allow continuous content (map, image) to span a flexible fold (not a hinge) | Pin dialogs centered on the fold |
| Keep selection and scroll on posture change | Restart route or reload data on fold change |
| Test at half-open with tabletop and book | Assume only folded/unfolded |

## Resizable and multi-window

- Free-form/desktop windows, split-screen (⅓–⅔), picture-in-picture, and iPad Stage Manager-like resizing change size continuously: do not do expensive work in `build` tied to size; use `LayoutBuilder`, debounce heavy recomputation.
- Never cache `MediaQuery.sizeOf` in `initState`; read in `build`.
- Minimum size: handle small windows (e.g. 300×300) gracefully; scroll instead of overflow.
- Multiple instances/windows: avoid global singletons assuming one activity; persist state via repositories.
- Camera/media: handle rotation/aspect via `OrientationBuilder` or sensor orientation separately from UI orientation.

## Large-screen quality tiers (Android)

Core checks: supports all orientations, resizes without losing state, appropriate nav (rail ≥600dp), content not stretched, keyboard/mouse support, stylus where relevant. Verify against current Play large-screen quality guidelines before release (verify).

## Keyboard, mouse, stylus

```dart
Shortcuts(
  shortcuts: {
    LogicalKeySet(LogicalKeyboardKey.control, LogicalKeyboardKey.keyN): const NewNoteIntent(),
    LogicalKeySet(LogicalKeyboardKey.meta, LogicalKeyboardKey.keyN): const NewNoteIntent(),
  },
  child: Actions(actions: {NewNoteIntent: CallbackAction<NewNoteIntent>(onInvoke: (_) => createNote())},
      child: Focus(autofocus: true, child: body)),
);
```
| Capability | Implementation |
|---|---|
| Hover | `InkWell`/buttons already; custom: `MouseRegion(cursor: SystemMouseCursors.click, onEnter:)` |
| Focus ring | ensure `focusColor`/`FocusableActionDetector`; visible ≥3:1 |
| Tab order | `FocusTraversalGroup`, `OrderedTraversalPolicy` |
| Scrollbars | `Scrollbar`/`RawScrollbar` for desktop/tablet lists |
| Context menu | `ContextMenuController`/`SelectionArea`, `MenuAnchor` for right-click |
| Drag & drop | `Draggable`/`DragTarget`; platform drops via package (verify) |
| Stylus | `Listener` with `PointerDeviceKind.stylus`; `PointerEvent.pressure`; palm rejection is platform handled |
| Text selection | wrap read-only content in `SelectionArea` |
| Esc closes dialogs | built in for `Dialog`; custom overlays need `CallbackShortcuts` |

## Emulation and testing

```
adb shell wm size 1840x2208 && adb shell wm density 420       # unfolded inner screen
# foldable emulator: Android Studio → Device Manager → "Resizable"/"7.6 Fold-in"; posture controls in extended controls (Virtual sensors)
```
Flutter widget tests can fake fold features: `tester.view.displayFeatures = [DisplayFeature(bounds: Rect.fromLTWH(390, 0, 20, 900), type: DisplayFeatureType.hinge, state: DisplayFeatureState.postureHalfOpened)];` (verify setter name on `TestFlutterView`), or wrap with `MediaQuery(data: base.copyWith(displayFeatures: [...]), child: …)`.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| App restarts on fold | `configChanges` missing (custom manifest) | restore Flutter default `configChanges` list |
| Content under hinge | ignoring display features | split at bounds |
| Locked portrait ignored on tablet | targetSdk 37 behavior | design for rotation |
| Keyboard shortcuts do nothing | no focus in tree | `Focus(autofocus: true)` ancestor |
| Hover flicker in lists | rebuilding `MouseRegion` per hover with state in parent | local `ValueNotifier` |
| Wrong layout in split-screen | used device size (`views.first.display.size`) | window `MediaQuery.sizeOf` |

## Checklist

- [ ] No orientation/resizability locks anywhere (Dart + AndroidManifest + Info.plist)
- [ ] Fold/unfold/half-open keep state; tested in emulator
- [ ] No interactive element across a hinge
- [ ] Keyboard navigation and shortcuts for primary flows; visible focus
- [ ] Widget tests with fake display features
