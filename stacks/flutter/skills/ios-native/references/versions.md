# iOS Reference (snapshot 2026-12-21)

## Platform and tooling

| Item | Value |
|---|---|
| Latest OS | **iOS / iPadOS / macOS / tvOS / visionOS / watchOS 27** (released Sept 14, 2026; iOS 27.0 build 24A437) |
| Xcode | **27** (27A266a, Sept 14, 2026); **27.1** adds iOS 27.1 SDK |
| Swift | **6.4** (language modes 6, 5, 4.2, 4) |
| Xcode 27 host | macOS Tahoe 26.4+, Apple silicon only |
| macOS 27 | Apple silicon only; macOS 26 is the last with Intel/Rosetta |
| Xcode 27 deployment target floor (macOS) | macOS 12 documented as minimum in later betas |

## App Store SDK requirements

| Rule | Date |
|---|---|
| Uploads must use Xcode 26+ and the iOS 26 / tvOS 26 / visionOS 26 / watchOS 26 SDK | Since Apr 28, 2026 |
| Uploads must use the **iOS 27** SDK (and other 27 SDKs) | Announced for **April 2027**; Apple has not published an exact date |
| iOS/iPadOS uploads must target iOS 13 or later | Listed in Apple "Upcoming Requirements" (check page; Flutter itself requires iOS 15) |

## iOS 27 SDK changes (from release notes and community summaries)

- **UIScene lifecycle required**: apps built with the iOS 27 SDK without scene-based lifecycle fail to launch.
- **`UIDesignRequiresCompatibility` ignored**: cannot opt out of Liquid Glass.
- New `@State` implementation via Swift macro (back-deploys to iOS 17-aligned OSes), a few source-compat exceptions.
- `TabView` selection behavior change.
- Apple Intelligence + Foundation Models framework updates; Core AI framework section in release notes.
- TLS 1.2 minimum enforced for MDM/profile distribution/software updates.
- Xcode 27 ships agent skills for modern Swift/SwiftUI guidance.

## Flutter on iOS

- Flutter 3.50 supports iOS 27 / Xcode 27 / macOS 27; reduced touch latency on iPhones; screenshot support back for devices.
- Flutter 3.47+: iOS minimum **15**, macOS **12**; SwiftPM default.
- Docs: https://docs.flutter.dev/platform-integration/ios/ios-latest

## Official links

- Upcoming requirements: https://developer.apple.com/news/upcoming-requirements/
- Latest releases feed: https://developer.apple.com/news/releases/
- Submit to the App Store: https://developer.apple.com/ios/submit/
- Xcode 27 release notes: https://developer.apple.com/documentation/xcode-release-notes/xcode-27-release-notes
- Xcode 27.1 release notes: https://developer.apple.com/documentation/xcode-release-notes/xcode-27_1-release-notes
- iOS & iPadOS 27 release notes: https://developer.apple.com/documentation/ios-ipados-release-notes/ios-ipados-27-release-notes
- Xcode system requirements: https://developer.apple.com/xcode/system-requirements/
- App Review Guidelines: https://developer.apple.com/app-store/review/guidelines/
- Human Interface Guidelines: https://developer.apple.com/design/human-interface-guidelines/
- Swift: https://www.swift.org / https://docs.swift.org
- SwiftUI docs: https://developer.apple.com/documentation/swiftui
- Privacy manifests: https://developer.apple.com/documentation/bundleresources/privacy-manifest-files
- App Store Connect release notes: https://developer.apple.com/help/app-store-connect/release-notes/
- Apple Developer Forums: https://developer.apple.com/forums

## Caveats

- Apple states it will not confirm future SDK cutoff dates before official announcement. Treat "April 2027" as announced guidance, not a fixed date.
- Some iOS 27 behavior items above come from a developer blog summary of beta notes; verify against the official release notes before relying on them.
