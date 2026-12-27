# Window size classes and responsive layout helpers

Read when: implementing the width→layout mapping, responsive padding/grids/typography, or debugging Flex/overflow problems.
Targets: Flutter 3.50, Dart 3.14. Flutter has no built-in window size class type in the framework (verify `package:flutter` and `material_ui` release notes); define your own. Imports via `material_ui` (verify).

## WindowClass

```dart
enum WindowClass {
  compact, medium, expanded, large, extraLarge;

  static WindowClass fromWidth(double w) => switch (w) {
        < 600 => compact,
        < 840 => medium,
        < 1200 => expanded,
        < 1600 => large,
        _ => extraLarge,
      };

  static WindowClass of(BuildContext c) => fromWidth(MediaQuery.sizeOf(c).width);   // rebuilds on size change only
  bool get isCompact => this == compact;
  bool atLeast(WindowClass o) => index >= o.index;
}
enum HeightClass { compact, medium, expanded;           // <480, 480-899, >=900
  static HeightClass of(BuildContext c) { final h = MediaQuery.sizeOf(c).height; return h < 480 ? compact : h < 900 ? medium : expanded; } }
```
Add a `LayoutBuilder` variant when a subtree sits inside a pane narrower than the window: classify by `constraints.maxWidth` of that pane, not the window.

```dart
class AdaptiveBuilder extends StatelessWidget {
  const AdaptiveBuilder({super.key, required this.builder});
  final Widget Function(BuildContext, WindowClass) builder;
  @override
  Widget build(BuildContext context) =>
      LayoutBuilder(builder: (c, box) => builder(c, WindowClass.fromWidth(box.maxWidth)));
}
```

## Responsive values

```dart
extension WindowValues on WindowClass {
  T pick<T>({required T compact, T? medium, T? expanded, T? large, T? extraLarge}) => switch (this) {
        WindowClass.compact => compact,
        WindowClass.medium => medium ?? compact,
        WindowClass.expanded => expanded ?? medium ?? compact,
        WindowClass.large => large ?? expanded ?? medium ?? compact,
        WindowClass.extraLarge => extraLarge ?? large ?? expanded ?? medium ?? compact,
      };
}
final pad = WindowClass.of(context).pick(compact: 16.0, medium: 24.0, expanded: 32.0);
```
Margins/gutters (Material): compact 16, medium 24, expanded+ 24–32 with max content width. Columns: 4 / 8 / 12.

## Content width

```dart
class MaxWidth extends StatelessWidget {
  const MaxWidth({super.key, this.width = 840, required this.child});
  final double width; final Widget child;
  @override
  Widget build(BuildContext context) =>
      Align(alignment: Alignment.topCenter, child: ConstrainedBox(constraints: BoxConstraints(maxWidth: width), child: child));
}
```
For scrollables apply it per sliver (`SliverConstrainedCrossAxis(maxExtent: 840, sliver: ...)`) so the scrollbar stays at window edge.

## Grids and lists

| Content | Widget |
|---|---|
| Uniform cards | `SliverGridDelegateWithMaxCrossAxisExtent(maxCrossAxisExtent: 320, mainAxisSpacing: 12, crossAxisSpacing: 12, childAspectRatio: …)`; prefer fixed `mainAxisExtent` for text-heavy cards |
| Variable height masonry | package (verify) or two-column `Row` of `Column`s for small data |
| Settings/forms | single column, `MaxWidth(600)` |
| Chips/tags | `Wrap(spacing, runSpacing)` |
| Table-like data | `LayoutBuilder` → `DataTable` ≥expanded, cards compact |
Lists on wide screens: switch to a grid or two panes instead of stretching tiles edge to edge.

## Flex rules

| Problem | Fix |
|---|---|
| "RenderFlex overflowed" in `Row` | wrap text child in `Flexible`/`Expanded`, `overflow: ellipsis`, or `Wrap` |
| "Vertical viewport was given unbounded height" | `ListView` inside `Column` → `Expanded`/`shrinkWrap` only for tiny lists; better `CustomScrollView` slivers |
| `Expanded` inside `SingleChildScrollView` | not allowed; use `ConstrainedBox(minHeight)` + `IntrinsicHeight` sparingly or slivers (`SliverFillRemaining`) |
| Cross-axis stretch unwanted | `crossAxisAlignment: start` |
| Equal-width buttons | `Row(children: [Expanded(..), Expanded(..)])` or `IntrinsicWidth` |
| Text wraps weirdly at 200% | no fixed heights; `minHeight` constraints instead |
| Centered column on tall screens | `ConstrainedBox(minHeight: viewportHeight)` inside scroll, `Spacer`s |
Use `Flex` directly when axis is data driven: `Flex(direction: wide ? Axis.horizontal : Axis.vertical, children: …)`.

## Typography and density

Scale type by role, not by width. Optionally `VisualDensity.comfortable` on touch ≥medium, `compact` for mouse-first desktop; keep touch targets ≥48dp when touch is possible. Respect user text scale (clamp only to 2.0 if layout cannot cope: `MediaQuery.withClampedTextScaling(maxScaleFactor: 2.0)`, never below 1.3).

## Insets

`SafeArea` for notches/cutouts/system bars; `MediaQuery.viewPaddingOf` vs `paddingOf` (padding excludes keyboard-consumed insets); `MediaQuery.viewInsetsOf` for keyboard; `MediaQuery.systemGestureInsetsOf` to keep swipe areas free (Android gestures). Display cutouts appear as `DisplayFeatureType.cutout`.

## Images/media

`Image` with `fit: BoxFit.cover` inside `AspectRatio`; `cacheWidth/cacheHeight` sized from `LayoutBuilder` × `devicePixelRatio` for big lists. Video: letterbox, support portrait and landscape, tabletop controls (see foldables).

## Preview and test sizes

```dart
testWidgets('home adapts', (t) async {
  for (final size in const [Size(360, 800), Size(700, 900), Size(1000, 700), Size(1400, 900)]) {
    t.view.physicalSize = size * 2; t.view.devicePixelRatio = 2;   // logical = physical / dpr
    addTearDown(t.view.reset);
    await pumpApp(t, const HomeScreen());
    expect(t.takeException(), isNull);       // overflow errors surface as exceptions
    expect(find.byType(NavigationBar), size.width < 600 ? findsOneWidget : findsNothing);
  }
});
```
Golden per breakpoint for key screens. Use `flutter run` resizable emulators and Chrome for rapid iteration.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Whole app rebuilds while resizing | `MediaQuery.of(context)` | `sizeOf` etc. |
| Layout flips at keyboard open | class from `size.height` or `of` including insets | use width only |
| Tablet shows stretched phone UI | no max width/panes | MaxWidth + list-detail |
| State lost on rotate/fold | state in widgets inside the switched branch | hoist to providers/controllers |
| Overflow only at 200% font | fixed heights | flexible layouts, tests at 2.0 |
| Grid items clipped | `childAspectRatio` too tight for text | `mainAxisExtent` or intrinsic card height |

## Checklist

- [ ] One `WindowClass` definition; no inline `width > 600` magic numbers
- [ ] No orientation locks
- [ ] Max content width on reading/forms
- [ ] Tests at four widths, no overflow exceptions
- [ ] State survives size changes
