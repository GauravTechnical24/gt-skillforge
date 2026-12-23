# AGENTS.md (iOS (Swift, SwiftUI))
Stack: Swift 6.4 · SwiftUI · @Observable · Swift concurrency · SwiftData or Core Data · Xcode 27
Commands: `xcodebuild -scheme <S> -destination 'platform=iOS Simulator,name=iPhone 16' test`
Rules: strict concurrency on; UI work on `@MainActor`; no force-unwraps in production code; privacy manifest and usage strings for every sensitive API; Keychain for secrets.
Skills to use: swiftui, swift-concurrency, ios-data-release, ios-testing-ui.
