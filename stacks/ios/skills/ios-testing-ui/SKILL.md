---
name: ios-testing-ui
description: Use when testing or debugging an iOS app: Swift Testing and XCTest, async tests, UI tests, snapshot tests, Instruments, memory/leaks, performance metrics and CI with xcodebuild.
---
# iOS testing and diagnostics

## Frameworks
- **Swift Testing** (`import Testing`, `@Test`, `#expect`, `#require`, `@Suite`, parameterized `@Test(arguments:)`) for new unit tests; **XCTest** remains for UI tests (`XCUIApplication`), performance tests (`measure`) and older suites. Both can coexist in one target.
```swift
@Test("applies discount", arguments: [(100.0, 10.0, 90.0), (0, 10, 0)])
func discount(total: Double, pct: Double, expected: Double) {
    #expect(PriceCalculator().apply(total, pct) == expected)
}
```
- Async: `async` test functions, `await confirmation { ... }` for callbacks/events; never `sleep` — use clocks (`Clock` protocol injection) or continuations.
- Isolation: ViewModels/stores marked `@MainActor` -> test with `@MainActor`. Inject dependencies through initializers/protocols; use fakes over mocks.
- **Traits**: `.tags(...)`, `.disabled("reason")`, `.timeLimit`, `.enabled(if:)`.

## UI tests
- Accessibility identifiers (`.accessibilityIdentifier("login.submit")`) for stable queries; prefer labels users see where possible. Launch arguments/environment to start in a known state (`app.launchArguments += ["-UITests"]`), stub network with a local server or a fake client.
- Keep UI tests few: critical journeys (onboarding, purchase, login). Page-object helpers for reuse. Test on small and large devices, dark mode, Dynamic Type largest size.
- Snapshot tests (swift-snapshot-testing) for view regressions across sizes/locales.

## Data layer tests
SwiftData: in-memory `ModelConfiguration(isStoredInMemoryOnly: true)`; Core Data: in-memory store type; test migrations from a prior store fixture.

## Instruments and diagnostics
- **Time Profiler** (CPU hot spots), **Allocations/Leaks** (memory growth, retain cycles: closures capturing `self` strongly, delegates not `weak`), **SwiftUI instrument** (body evaluations/view updates), **Hangs** and **Animation Hitches**, **Network**, **Energy**.
- Profile a **Release** build on a real device. Compare before/after traces.
- Thread Sanitizer and Main Thread Checker in the scheme for concurrency bugs; Address Sanitizer for memory bugs; enable Strict Concurrency checking and fix warnings.
- Crash and hang data: Xcode Organizer, MetricKit; symbolicate with dSYMs (keep them for every release).

## CI
```bash
xcodebuild test -scheme App -destination 'platform=iOS Simulator,name=iPhone 16' -resultBundlePath build/Tests.xcresult
```
Pin Xcode version in CI, cache SPM, collect `.xcresult`, fail on warnings in new code, run UI tests on a smaller matrix. Verify the simulator names exist in the installed Xcode (`xcrun simctl list devices`).

## Done
Tests cover success, failure, empty and cancellation paths · no new strict-concurrency warnings · Instruments check for list/scroll/launch changes · accessibility identifiers added for new UI.
