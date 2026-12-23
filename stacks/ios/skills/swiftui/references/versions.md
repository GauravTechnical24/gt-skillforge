# iOS versions (checked 2026-12-21)

- Xcode 27 (27A266a) and iOS/iPadOS/macOS 27 released 2026-09-14; Swift 6.4. Xcode 27 needs macOS Tahoe 26.4+, Apple silicon.
- App Store uploads currently require Xcode 26 / iOS 26 SDK. iOS 27 SDK requirement announced for April 2027 (exact date unconfirmed: check Apple Developer News).
- iOS 27 SDK: UIScene lifecycle required (apps without it fail to launch); `UIDesignRequiresCompatibility` ignored.
- Foldable iPhone ("iPhone Duo") is referenced by Expo SDK 58 (`expo-hinge`) and press reports; shipping hardware not confirmed here.
- Sources: developer.apple.com (release notes, Upcoming Requirements), swift.org, expo.dev/changelog/sdk-58.
