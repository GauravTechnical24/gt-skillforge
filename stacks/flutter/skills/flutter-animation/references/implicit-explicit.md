# Implicit and explicit animations

Read when: implementing UI motion, staggered sequences, spring/physics, gesture-driven animation or route transitions, or testing animations.
Targets: Flutter 3.50, Dart 3.14. Imports via `material_ui` (verify) or `flutter/widgets.dart` for pure widgets.

## Implicit

```dart
AnimatedContainer(
  duration: Motion.normal, curve: Motion.curve,
  padding: EdgeInsets.all(selected ? 16 : 8),
  decoration: BoxDecoration(color: selected ? cs.primaryContainer : cs.surface, borderRadius: Radii.md),
  child: child,
);

AnimatedSwitcher(
  duration: Motion.normal,
  transitionBuilder: (c, a) => FadeTransition(opacity: a, child: ScaleTransition(scale: Tween(begin: .95, end: 1.0).animate(a), child: c)),
  child: Text('$count', key: ValueKey(count)),         // key changes → animates
);

TweenAnimationBuilder<double>(
  tween: Tween(begin: 0, end: progress), duration: Motion.slow, curve: Curves.easeOutCubic,
  builder: (context, v, child) => LinearProgressIndicator(value: v),
);
```
Custom implicit widget: extend `ImplicitlyAnimatedWidget` + `ImplicitlyAnimatedWidgetState` and override `forEachTween` (rare).
`AnimatedSwitcher` needs a different `key` for the new child; `layoutBuilder` to avoid size jumps (`AnimatedSize` wrapper helps).

## Explicit

```dart
class Pulse extends StatefulWidget { const Pulse({super.key, required this.child}); final Widget child; @override State<Pulse> createState() => _PulseState(); }

class _PulseState extends State<Pulse> with SingleTickerProviderStateMixin {
  late final AnimationController _c = AnimationController(vsync: this, duration: const Duration(milliseconds: 900));
  late final Animation<double> _scale = Tween(begin: 1.0, end: 1.08).animate(CurvedAnimation(parent: _c, curve: Curves.easeInOut));

  @override
  void initState() { super.initState(); _c.repeat(reverse: true); }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (MediaQuery.disableAnimationsOf(context)) { _c.stop(); } else if (!_c.isAnimating) { _c.repeat(reverse: true); }
  }

  @override
  void dispose() { _c.dispose(); super.dispose(); }

  @override
  Widget build(BuildContext context) => ScaleTransition(scale: _scale, child: widget.child);
}
```
Rules: dispose controllers; `CurvedAnimation` over a long-lived controller leaks listeners unless disposed (3.x: `CurvedAnimation.dispose()`; prefer `.drive(CurveTween(curve:))`: `_c.drive(CurveTween(curve: Curves.easeInOut)).drive(Tween(begin: 1.0, end: 1.08))`).
Use `AnimatedBuilder(animation: _c, child: staticChild, builder: (context, child) => Transform.translate(offset: Offset(0, 20 * (1 - _c.value)), child: child))`.
Built-in transitions: `FadeTransition`, `SlideTransition`, `ScaleTransition`, `RotationTransition`, `SizeTransition`, `PositionedTransition`, `DecoratedBoxTransition`.

## Stagger

```dart
final _list = [for (var i = 0; i < n; i++)
  CurvedAnimation(parent: _c, curve: Interval(i * 0.1, (i * 0.1 + 0.4).clamp(0, 1), curve: Curves.easeOut))];
// each item: FadeTransition(opacity: _list[i], child: SlideTransition(position: Tween(begin: const Offset(0, .1), end: Offset.zero).animate(_list[i]), child: item))
```
For lists run the entrance once (`_played` flag), not on every rebuild or scroll back. For long lists animate only first screenful.

## Physics and gestures

```dart
final spring = SpringDescription.withDampingRatio(mass: 1, stiffness: 300, ratio: 0.8);
void _release(DragEndDetails d) {
  final velocity = d.velocity.pixelsPerSecond.dx / context.size!.width;
  _c.animateWith(SpringSimulation(spring, _c.value, target, velocity));    // continuous with the gesture's velocity
}
```
Drag-driven: `onHorizontalDragUpdate → _c.value += delta / width`, `onDragEnd → fling/animateTo(0 or 1)`. `GestureDetector` + `Listener` for raw pointers; `Dismissible`, `DraggableScrollableSheet`, `ReorderableListView` cover common cases. `controller.fling(velocity:)` for simple momentum.

## Custom painter animation

```dart
CustomPaint(painter: WavePainter(progress: _c), size: const Size(200, 40))
class WavePainter extends CustomPainter {
  WavePainter({required this.progress}) : super(repaint: progress);   // repaints without rebuilding widget
  final Animation<double> progress;
  @override void paint(Canvas canvas, Size size) {...}
  @override bool shouldRepaint(WavePainter old) => old.progress != progress;
}
```

## Route transitions

```dart
ThemeData(pageTransitionsTheme: const PageTransitionsTheme(builders: {
  TargetPlatform.android: PredictiveBackPageTransitionsBuilder(),
  TargetPlatform.iOS: CupertinoPageTransitionsBuilder(),
}));
// custom per route (go_router): CustomTransitionPage(transitionsBuilder: ...)
// Material motion: SharedAxisTransition(animation:, secondaryAnimation:, transitionType: SharedAxisTransitionType.horizontal, child:)  // animations package
```
Dialog/sheet: `showGeneralDialog(transitionBuilder:)`; `showModalBottomSheet(sheetAnimationStyle: AnimationStyle(duration:, curve:))`.

## Choosing curves/durations (tokens)

| Intent | Curve | Duration |
|---|---|---|
| Enter | `Curves.easeOutCubic` / `Easing.emphasizedDecelerate` | 250–400 |
| Exit | `Curves.easeInCubic` / `Easing.emphasizedAccelerate` | 150–250 |
| Move on screen | `Curves.easeInOutCubicEmphasized` | 300–500 |
| Feedback (press) | `Curves.easeOut` | 80–120 |
| Elastic/playful | spring simulation | physics-based |
`Easing.*` availability: verify in installed SDK.

## Testing

```dart
testWidgets('panel expands', (t) async {
  await pumpApp(t, const Panel());
  await t.tap(find.byType(Toggle));
  await t.pump();                                   // start
  await t.pump(const Duration(milliseconds: 150));  // mid-animation assertions
  expect(t.getSize(find.byType(Panel)).height, inExclusiveRange(48, 200));
  await t.pump(const Duration(milliseconds: 200));
  expect(t.getSize(find.byType(Panel)).height, 200);
});
```
Repeating animations: `pump(Duration)` only; for goldens pass `MediaQuery(disableAnimations: true)` or stop controllers. Verify controllers disposed: tests fail on pending tickers ("A Ticker was active when disposed").

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| "setState called after dispose" | listener not removed / controller not disposed | dispose, `if (mounted)` |
| Jank during list entrance | animating every item at once | animate visible only; transform/opacity |
| Animation restarts on every rebuild | controller created in `build` / key changes | State-owned controller, stable keys |
| `AnimatedSwitcher` doesn't animate | same key/type | provide `ValueKey` |
| Hero flies wrong | duplicate tags in list | tag = entity id, unique per visible page |
| `pumpAndSettle` timeout | infinite animation (spinner, repeat) | `pump(Duration)` |
| Wrong direction in RTL | hard-coded Offset | `Directionality`-aware offsets |

## Checklist

- [ ] Simplest animation primitive used; controllers disposed
- [ ] Static child passed to `AnimatedBuilder`
- [ ] Durations/curves from tokens; reduced motion honored
- [ ] No animation on critical blocking paths
- [ ] Tested mid-animation and final states
