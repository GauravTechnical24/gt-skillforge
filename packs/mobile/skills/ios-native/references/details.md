# iOS details (snapshot 2026-12-21)

# iOS Native (baseline: Xcode 27, Swift 6.4, iOS 27)

## Release facts (verified Dec 2026)

- Xcode 27 (27A266a) and iOS/iPadOS/macOS/tvOS/visionOS/watchOS 27 shipped **Sept 14, 2026**. Xcode 27.1 adds iOS 27.1 SDK.
- Swift 6.4 ships with Xcode 27 (language modes 6, 5, 4.2, 4).
- Xcode 27 needs macOS Tahoe 26.4+, Apple silicon only. macOS 27 is Apple silicon only.
- **Current App Store rule:** uploads must be built with Xcode 26+ and the iOS 26 SDK (since Apr 28, 2026).
- **Announced:** from **April 2027** uploads must use the iOS 27 SDK (exact date not yet confirmed by Apple; watch Apple Developer News).

## iOS 27 SDK changes to prepare for

- **Scene-based lifecycle is required.** Apps built with the iOS 27 SDK that don't adopt UIScene fail to launch. Migrate `AppDelegate`-only apps to `UIApplicationSceneManifest` + `SceneDelegate` (or SwiftUI `App`).
- **`UIDesignRequiresCompatibility` is ignored** with the iOS 27 SDK; Liquid Glass can no longer be opted out of. Test your UI with the new design.
- New `@State` implementation (Swift macro) back-deploys to iOS 17-aligned OSes; a few source-compat exceptions exist. Read the iOS 27 release notes.
- TabView selection behavior changed; verify tab navigation.
- Foundation Models / Apple Intelligence frameworks are available where supported.

## Swift concurrency (Swift 6 mode)

- Mark UI-facing types `@MainActor`. Use `async/await` and structured concurrency; avoid unchecked `Task.detached`.
- Make shared types `Sendable`; prefer value types and actors for shared mutable state.
- Migrate incrementally: fix warnings in Swift 5 mode with strict concurrency, then flip to Swift 6.

## SwiftUI rules

- Small views, state in `@Observable` models (Observation framework), `@State` for local, `@Bindable` for bindings.
- `NavigationStack` with typed path; `.task` for async loading; handle cancellation.
- Use semantic colors, Dynamic Type, SF Symbols, accessibility labels.

## Project settings checklist

- Deployment target: respect the project. Flutter 3.47+ requires iOS 15 minimum.
- Capabilities and entitlements match features; keep minimal.
- Info.plist usage descriptions for every permission (`NSCameraUsageDescription`, etc.).
- `PrivacyInfo.xcprivacy` for the app and third-party SDKs (required-reason APIs).
- Dependencies via Swift Package Manager where possible. CocoaPods remains but SPM is Flutter's default.
- Signing: automatic for dev, explicit profiles/App Store Connect API keys in CI.

## Flutter's ios/ folder

- Flutter 3.50 supports Xcode 27/iOS 27. Keep Flutter updated; do not hand-edit generated plugin registrants.
- Enable Swift Package Manager integration (`flutter config --enable-swift-package-manager` if not default) and migrate plugins that still use Pods only when needed.
- Run on a real device and simulator; Intel Macs are warned by the Flutter CLI.
- `platform :ios, '15.0'` in `Podfile` when using CocoaPods; match the Xcode Runner target.

## Commands

```
xcodebuild -scheme App -destination 'platform=iOS Simulator,name=iPhone 17' build test
xcrun simctl list devices
swift build   # for packages
```
Adjust the simulator name to one installed locally (`xcrun simctl list`).
