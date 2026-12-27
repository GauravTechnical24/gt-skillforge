---
name: ios-native
description: Use for Swift, SwiftUI/UIKit, Xcode settings, Info.plist, entitlements, privacy manifests, iOS 27 SDK rules, native or in Flutter ios/.
---

# iOS (baseline Xcode 27 / Swift 6.4 / iOS 27, checked 2026-12-21)

## Rules

- UIScene lifecycle is required for apps built with the iOS 27 SDK. `UIDesignRequiresCompatibility` is ignored; test the system design.
- App Store uploads currently need Xcode 26 / iOS 26 SDK; iOS 27 SDK is announced for April 2027 (confirm date in Apple Developer News).
- Swift 6: UI types `@MainActor`, `Sendable` shared types, structured concurrency, avoid unchecked `Task.detached`. Migrate by fixing strict-concurrency warnings first.
- SwiftUI: small views, `@Observable` models, `@State` local only, `NavigationStack` with typed path, `.task` for async work with cancellation, Dynamic Type, semantic colors, accessibility labels.
- Info.plist usage string for every permission; `PrivacyInfo.xcprivacy` for app and SDKs; minimal entitlements.
- Prefer Swift Package Manager. Never hand-edit generated Flutter plugin registrants.
- Foldable iPhone: unconfirmed; use size classes and safe areas only.

## Commands

```
xcodebuild -scheme App -destination 'platform=iOS Simulator,name=<installed device>' build test
xcrun simctl list devices
```

## References

| File | Read when |
|---|---|
| `references/versions.md` | exact Xcode, SDK and requirement versions |
| `references/details.md` | iOS 27 changes, Swift 6, project checklist |
| `references/cheatsheet.md` | commands, scene manifest, plist strings, App Store checks |
| `references/flutter-ios-integration.md` | editing ios/ in Flutter: Info.plist, universal links, push, extensions, SwiftPM, add-to-app |
| `references/swift-swiftui-patterns.md` | native Swift/SwiftUI, Observation, concurrency, tests |
