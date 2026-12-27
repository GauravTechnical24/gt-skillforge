---
name: flutter-animation
description: Use for Flutter animation and motion: implicit/explicit animations, hero and page transitions, Rive and Lottie, springs, staggered effects, animation performance and reduced-motion support.
---

# Flutter Animation and Motion

Targets: Flutter 3.50 (Impeller default), `animations` package for Material motion, Rive and Lottie packages (verify versions via `flutter pub add`; Rive's runtime API changed in 0.14: verify).

## Quick rules

- Choose the simplest tool: implicit animation widget → `TweenAnimationBuilder` → explicit `AnimationController` → custom painter/ticker. Do not reach for controllers when `AnimatedContainer`/`AnimatedSwitcher` works.
- Controllers belong in `State` with `SingleTickerProviderStateMixin` (`TickerProviderStateMixin` for several), `vsync: this`, and `dispose()`. Never create controllers in `build`.
- Animate with `AnimatedBuilder`/`*Transition` widgets and pass static subtrees as `child:` so they are not rebuilt per frame. Never call `setState` in an animation listener for per-frame UI.
- Animate transform/opacity (compositor-friendly: `Transform`, `FadeTransition`, `SlideTransition`, `ScaleTransition`), avoid animating layout (size/padding of big trees) every frame.
- Wrap independently repainting animated areas in `RepaintBoundary`; avoid `Opacity` with animated children (use `FadeTransition`), avoid `ClipRRect`/`saveLayer` heavy effects in lists.
- Durations: micro 100–150 ms, standard 200–300 ms, large/page 300–500 ms; decelerate in (`easeOutCubic`/`Easing.emphasizedDecelerate`), accelerate out. Keep durations/curves as tokens.
- Respect `MediaQuery.disableAnimationsOf(context)`: shorten to zero, skip parallax/loops. Provide pause controls for loops >5 s.
- Motion must carry meaning (state change, hierarchy, feedback); no decorative motion on critical paths (login, checkout submit).
- Hero: unique tags per route pair (use entity id), same widget type on both ends, `Material` wrapper for text during flight (`flightShuttleBuilder`).
- Page transitions: set once in `pageTransitionsTheme`; use `animations` package (`SharedAxisTransition`, `FadeThroughTransition`, `OpenContainer`) for Material motion; Android predictive back via `PredictiveBackPageTransitionsBuilder`.
- Rive for interactive state machines; Lottie for one-shot/looping vector illustrations; both: preload, dispose controllers, bundle small files, test on low-end devices.
- Profile on a real device in `--profile` with DevTools Performance (raster and UI threads); target <16 ms (<8 ms for 120 Hz).
- Tests: `tester.pump(Duration)` stepping, never `pumpAndSettle` with infinite animations; disable animations in goldens (`debugDisableAnimations`-like via `MediaQuery`).

## Decision table

| Need | Use |
|---|---|
| Property changes on state change | `AnimatedContainer/Opacity/Align/Padding/Positioned/Size/CrossFade` |
| Swap one child for another | `AnimatedSwitcher` (+ `transitionBuilder`) |
| Animate any value once to a target | `TweenAnimationBuilder<T>` |
| Looping, sequencing, play/pause, gestures | explicit `AnimationController` |
| Many items entering/leaving a list | `AnimatedList` / `SliverAnimatedList` or `AnimatedSwitcher` per item |
| Shared element between routes | `Hero` |
| Container → page expansion | `OpenContainer` (animations package) |
| Physics (fling, spring) | `SpringSimulation` / `controller.animateWith` |
| Stagger/chain effects with low boilerplate | `flutter_animate` (verify) |
| Designer-authored interactive | Rive state machine |
| After Effects illustration | Lottie |
| Custom drawing animation | `CustomPainter(repaint: animation)` |

## References

| File | Read when |
|---|---|
| `references/implicit-explicit.md` | choosing/implementing implicit & explicit animations, staggering, springs, gestures-driven motion, route transitions, testing |
| `references/rive-lottie-hero.md` | Rive/Lottie integration, Hero and shared-element transitions, Material motion package, loading and error handling |
| `references/animation-performance.md` | jank diagnosis, raster/UI thread, Impeller, RepaintBoundary, shader/saveLayer pitfalls, reduced motion, accessibility |
