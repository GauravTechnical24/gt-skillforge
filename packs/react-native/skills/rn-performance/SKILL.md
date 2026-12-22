---
name: rn-performance
description: Use for React Native performance: slow lists, re-renders, startup time, animation jank, bundle and memory issues. Measure, fix, re-measure.
---

# React Native performance

Measure on a **release build on a real mid-range device**; dev mode is not representative. Tools: React Native DevTools profiler, Hermes sampling profiler, Xcode Instruments, Android Studio Profiler/Perfetto.

| Symptom | Fix |
|---|---|
| Janky long lists | `FlashList` (or tuned `FlatList`: `keyExtractor`, `getItemLayout`, `windowSize`), memoized row components, no inline objects/functions in `renderItem`, paginate |
| Re-render storms | split components, narrow store selectors, `React.memo` only after profiling; React Compiler if the project enabled it |
| Animation jank | Reanimated worklets on the UI thread; no JS-driven animation of layout props; gesture-handler |
| Slow startup | defer non-critical init, lazy-load screens, trim dependencies, inline requires, Hermes bytecode (default) |
| Big JS work | move off the UI thread (worklets/background task) or to a native module |
| Images | right-size, cache (`expo-image`), modern formats, avoid layout shift |
| Memory | clear timers/listeners/subscriptions in effect cleanup, avoid retaining large arrays in closures |
| Bundle size | analyze with a bundle visualizer, remove unused packages, avoid whole-library imports |

Rules: one change at a time, record before/after numbers with device and build type; do not add memoization speculatively.
