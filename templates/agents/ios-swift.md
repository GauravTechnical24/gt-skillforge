# AGENTS.md (iOS native)
Stack: Xcode 27 · Swift 6.4 · SwiftUI · Observation (`@Observable`) · SwiftData or Core Data
Commands: `xcodebuild -scheme <App> -destination 'platform=iOS Simulator,name=<installed device>' build test`
Rules: UI types `@MainActor`; UIScene lifecycle; Keychain for secrets; usage string per permission; privacy manifest; size classes not device idioms.
Skills to use: swiftui, swift-concurrency, ios-data-release.
