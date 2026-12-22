---
name: swiftui
description: Use for SwiftUI and iOS UI: views, @Observable state, navigation, adaptive layout (iPad, size classes, foldable), accessibility, Liquid Glass.
---

# SwiftUI (Xcode 27 / iOS 27)

- Small views; state in `@Observable` models (Observation); `@State` for view-local value state only; `@Bindable` for bindings into models; `@Environment` for shared services.
- Navigation: `NavigationStack` with a typed `path`, `NavigationSplitView` for iPad/large screens. Load data with `.task` (auto-cancelled) and handle cancellation.
- Adaptive: size classes and `ViewThatFits`/`Layout`, never device idioms; support iPad multitasking and resizable windows; honor safe areas and keyboard. Foldable iPhone support is unconfirmed: use size classes only.
- Accessibility: labels/hints/traits, Dynamic Type up to accessibility sizes, semantic colors, contrast, VoiceOver order, Reduce Motion.
- Design: build with the current SDK and test the system (Liquid Glass) look; `UIDesignRequiresCompatibility` is ignored when built with the iOS 27 SDK.
- Performance: stable `id`s in `ForEach`; avoid heavy work in `body`; `LazyVStack` for long lists; profile with Instruments (SwiftUI template) before tuning.
- UIKit interop only when SwiftUI cannot do it (`UIViewRepresentable`).
- Previews for each state; unit-test models, XCUITest for key flows; Swift Testing (`@Test`, `#expect`) for new unit tests.

Versions and deadlines: `references/versions.md`. Concurrency rules: `swift-concurrency`. Data/privacy/release: `ios-data-release`.
