# Rive, Lottie, Hero and Material motion

Read when: adding vector/interactive animations, shared-element transitions, or Material motion patterns.
Targets: Flutter 3.50; `rive`, `lottie`, `animations`, `flutter_animate` (verify versions with `flutter pub add`). Rive's Flutter runtime changed its API in 0.14; examples below use the newer style and are marked (verify).

## Choose

| Tool | Use | Avoid |
|---|---|---|
| Lottie (`lottie`) | After Effects/Bodymovin JSON: onboarding art, success checkmarks, empty states | complex interactivity, huge files, unsupported AE features |
| Rive (`rive`) | interactive state machines (hover/press/inputs), game-like UI, characters, loaders reacting to progress | when a simple tween does it |
| `AnimatedIcon`/`AnimatedSwitcher` | icon morphs | |
| `flutter_animate` | declarative chaining on any widget | per-frame heavy effects |
| Custom painter | data-driven drawings | |

## Lottie

```dart
class SuccessCheck extends StatefulWidget { const SuccessCheck({super.key, this.onDone}); final VoidCallback? onDone; @override State<SuccessCheck> createState() => _S(); }
class _S extends State<SuccessCheck> with SingleTickerProviderStateMixin {
  late final AnimationController _c = AnimationController(vsync: this);
  @override void dispose() { _c.dispose(); super.dispose(); }
  @override
  Widget build(BuildContext context) {
    if (MediaQuery.disableAnimationsOf(context)) return const Icon(Icons.check_circle, size: 96);   // static fallback
    return Lottie.asset('assets/lottie/success.json',
      controller: _c, repeat: false, frameRate: FrameRate.max,
      onLoaded: (comp) => _c..duration = comp.duration..forward().whenComplete(() => widget.onDone?.call()),
      errorBuilder: (_, __, ___) => const Icon(Icons.check_circle, size: 96));
  }
}
```
Tips: `.lottie` (dotLottie, zipped) smaller via `Lottie.asset('x.lottie', decoder: LottieComposition.decodeZip)` (verify); keep JSON <100 KB; avoid masks/mattes/expressions; `LottieBuilder.network` only with caching and error UI; pre-warm with `AssetLottie('...').load()` in route preloading; `renderCache: RenderCache.raster` for lists (memory trade-off). Test on low-end Android. Dispose controller; pause when off-screen (`TickerMode` does this automatically).

## Rive (new runtime API, verify against installed version)

```
flutter pub add rive
```
```dart
class RiveButton extends StatefulWidget { const RiveButton({super.key}); @override State<RiveButton> createState() => _RiveButtonState(); }
class _RiveButtonState extends State<RiveButton> {
  late final FileLoader _file = FileLoader.fromAsset('assets/rive/button.riv', riveFactory: Factory.rive);
  @override void dispose() { _file.dispose(); super.dispose(); }
  @override
  Widget build(BuildContext context) => RiveWidgetBuilder(
        fileLoader: _file,
        stateMachineSelector: StateMachineSelector.byName('Main'),
        builder: (context, state) => switch (state) {
          RiveLoading() => const SizedBox.shrink(),
          RiveFailed() => const Icon(Icons.error_outline),
          RiveLoaded() => RiveWidget(controller: state.controller, fit: Fit.contain),
        },
      );
}
// inputs: state.controller.stateMachine.number('progress')?.value = 0.7; .boolean('hover')?.value = true; .trigger('press')?.fire();
```
Older API (`RiveAnimation.asset`, `StateMachineController.fromArtboard`, `SMIInput`) is deprecated in new releases: check the package changelog and migration notes before upgrading (verify). Assets: declare in `pubspec.yaml`, keep `.riv` small, prefer one artboard per widget, load once and reuse. Drive from app state: map provider values to state machine inputs in `ref.listen`. Provide static fallback for reduced motion and load failure.

## Hero

```dart
// list
Hero(tag: 'photo-${item.id}', child: ClipRRect(borderRadius: Radii.md, child: Image.network(item.thumb)));
// detail
Hero(tag: 'photo-${item.id}', child: Image.network(item.full),
  flightShuttleBuilder: (ctx, anim, dir, from, to) => ScaleTransition(scale: anim.drive(Tween(begin: .95, end: 1)), child: to.widget));
```
Rules: one tag per visible Hero per route; same tag in both routes; wrap text heroes in `Material(type: MaterialType.transparency)`; heroes inside shell/nested navigators only animate within the same navigator; use `HeroMode(enabled: false)` for off-screen tabs; with go_router build the page with `CustomTransitionPage`/default so the route is a `PageRoute`. For placeholders use `placeholderBuilder`. Avoid Hero for entire screens (use `OpenContainer`). Image caching: same `ImageProvider` on both ends so no flicker (`precacheImage`).

## Material motion (`animations` package)

| Pattern | Widget | Use |
|---|---|---|
| Container transform | `OpenContainer(closedBuilder, openBuilder, transitionType: ContainerTransitionType.fade)` | card → detail |
| Shared axis | `SharedAxisTransition` + `PageTransitionSwitcher` | steps in a flow, tabs |
| Fade through | `FadeThroughTransition` | bottom nav destinations without relation |
| Fade | `FadeScaleTransition` | dialogs/menus |
`PageTransitionSwitcher(reverse: goingBack, transitionBuilder: (c, a, sa) => SharedAxisTransition(...), child: step)`. With go_router `ShellRoute`/branches animation customization requires `navigatorContainerBuilder` (verify) or switch inside the shell widget.

## flutter_animate (optional)

```dart
Text('Hi').animate().fadeIn(duration: 300.ms).slideY(begin: .2, curve: Curves.easeOut)
list.animate(interval: 60.ms).fadeIn().slideX(begin: -.1)
```
Wraps controllers for you; mind `onPlay: (c) => c.repeat()` disposal handled; respect reduced motion by gating `.animate(autoPlay: !reduce)`. Verify package maintenance before adopting.

## Loading and progress affordances

Skeletons: static placeholder boxes or subtle opacity pulse (no shimmer packages needed); `CircularProgressIndicator.adaptive`; determinate progress for uploads; avoid blocking spinners >1 s without context. Pull-to-refresh: `RefreshIndicator.adaptive`.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Rive/Lottie blank | asset not in pubspec / wrong path / unsupported features | declare asset, check console, simplify file |
| Rive API errors after upgrade | runtime API migration | follow changelog; pin version |
| Lottie janks in lists | many concurrent animations, large comps | one at a time, `RenderCache.raster`, static fallback |
| Hero jumps | image sizes/fit differ, no shared provider | same fit/aspect; precache |
| Hero in tabs plays on tab switch | heroes in all branches active | `HeroMode(enabled: isActive)` |
| Memory growth | many animation files loaded | dispose, reuse composition, smaller assets |
| Motion-sick users | loops, parallax | honor reduced motion |

## Checklist

- [ ] Asset size budget set (Lottie <100 KB, Rive <500 KB typical) and verified
- [ ] Static fallback for load failure and reduced motion
- [ ] Controllers/files disposed
- [ ] Hero tags unique and tested on back navigation
- [ ] Tested on a low-end Android device
