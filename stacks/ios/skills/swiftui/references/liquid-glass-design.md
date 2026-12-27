# Liquid Glass, design system and SwiftUI performance

Read when: adopting Liquid Glass (iOS 26+ design), building a design system, theming/Dynamic Type, or optimizing SwiftUI rendering. API names from iOS 26 docs; confirm in current Xcode docs (verify), and check iOS 27 changes in release notes.

## Adoption rules
- Rebuild with the current SDK first: standard controls (bars, tab bars, sheets, toolbars, buttons) adopt the new material automatically. The `UIDesignRequiresCompatibility` opt-out is ignored when building with the iOS 27 SDK, so plan to ship the new design.
- Remove custom backgrounds on nav bars, toolbars and tab bars; custom opaque fills fight the material.
- Glass is for the **navigation/control layer floating above content**, not content itself. Never glass-on-glass; limit to few elements per screen.
- Prefer system styles: `.buttonStyle(.glass)`, `.buttonStyle(.glassProminent)`, toolbar items (`ToolbarSpacer`, grouped items), `ToolbarItemGroup`.

## Custom glass
```swift
Text("Now playing").padding().glassEffect()                                   // default capsule shape
Image(systemName: "play.fill").padding().glassEffect(.regular.interactive(), in: .circle)

GlassEffectContainer(spacing: 24) {                                            // groups glass so it blends/morphs
    HStack(spacing: 24) {
        ForEach(actions) { a in
            Button(a.title, systemImage: a.symbol) { a.run() }.buttonStyle(.glass)
        }
    }
}
```
- `glassEffect(_:in:)` with `.regular`, `.clear`, `.tint(_:)`, `.interactive()`; group related glass in `GlassEffectContainer`; morph transitions with `glassEffectID(_:in:)` + `@Namespace` (verify signatures).
- Legibility: `.clear` needs a dimming layer over bright media; test over photos, video, light/dark, Increase Contrast, Reduce Transparency (system falls back to more opaque).
- Scroll edge effects (`scrollEdgeEffectStyle`) and `backgroundExtensionEffect` make content run under bars (verify names).
- Don't tint everything: tint conveys primary action only.

## Compatibility
```swift
extension View {
    @ViewBuilder func adaptiveGlass() -> some View {
        if #available(iOS 26, *) { self.glassEffect() } else { self.background(.ultraThinMaterial, in: Capsule()) }
    }
}
```
Wrap new APIs behind small modifiers in the design system; never scatter `#available` through screens.

## Design system structure
```swift
enum Spacing { static let xs: CGFloat = 4, s = 8, m = 16, l = 24 }
struct AppTheme { var accent: Color; var corner: CGFloat }
extension EnvironmentValues { @Entry var theme = AppTheme(accent: .accentColor, corner: 12) }
```
- Colors in the asset catalog with light/dark/high-contrast variants; reference via generated symbols (`Color.brand`, Xcode "Generate Asset Symbol Extensions").
- Typography with text styles (`.font(.title2)`), custom fonts via `Font.custom(_, size:, relativeTo:)` so Dynamic Type scales.
- Scalable metrics: `@ScaledMetric(relativeTo: .body) var iconSize = 24`.
- Semantic colors (`.primary`, `.secondary`, `Color(.systemBackground)`), SF Symbols with `.symbolRenderingMode`, `symbolEffect` for feedback; `ContentUnavailableView` for empty/error states; `.sensoryFeedback` for haptics.
- Provide `PreviewModifier` or `#Preview` traits for dark mode, large text, RTL, iPad.

## Rendering performance
| Tip | Why |
|---|---|
| Keep `body` cheap; precompute in model | body runs often |
| Stable `id` in `ForEach` | diffing cost, state loss |
| `LazyVStack`/`List` for long data; `VStack` for short | lazy creation |
| Avoid `AnyView`; use `@ViewBuilder`/generics | type-erased diffing |
| `Equatable` subviews (`.equatable()`) when inputs are heavy | skip body |
| Offload image decode: `AsyncImage` or downsample with `ImageIO` thumbnails | memory |
| `drawingGroup()` only for complex vector compositing | extra offscreen pass cost |
| Avoid `GeometryReader` in lists; prefer `onGeometryChange` | layout thrash |
| `Self._printChanges()` (debug) to see why body ran | diagnosis |
Use Instruments > SwiftUI template (View Body, Update Groups, Causes) and Hitches; see the testing skill for profiling workflow.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Glass unreadable over content | `.clear` on busy background | `.regular` or add scrim |
| Double material look in bars | custom `.background` on toolbar | remove; use defaults |
| Fonts don't scale | fixed `.system(size:)` | text styles / `relativeTo` |
| Layout clips at AX5 size | fixed frames | flexible frames, `ViewThatFits`, `minHeight` |
| Build error on older OS | iOS 26 symbol without `#available` | design-system wrapper |
| App looks old on new OS | opted out via plist | remove `UIDesignRequiresCompatibility` |

## Checklist
- [ ] Standard components used; custom chrome removed
- [ ] Glass limited to floating controls, grouped in container, readable in all appearances
- [ ] Dynamic Type through largest accessibility size; Reduce Transparency/Motion checked
- [ ] Availability wrappers centralized
