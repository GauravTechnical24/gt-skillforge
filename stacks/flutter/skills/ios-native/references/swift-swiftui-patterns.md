# Swift, SwiftUI and native iOS patterns

Read when: writing native Swift/SwiftUI screens, plugin native code, concurrency, Observation, persistence or tests for native iOS.
Targets: Swift 6.x, iOS 15-27, Xcode 27, Swift Testing. Sources: developer.apple.com/documentation/swiftui, swift.org (verify API availability per deployment target: `@Observable` needs iOS 17; use `ObservableObject` for iOS 15-16).

## Structure

```
App/ (entry, DI)   Features/<Name>/{View, ViewModel, Model}   Core/{Networking, Storage, Design}
```

## Observation and views

```swift
@Observable @MainActor
final class NotesModel {
  private(set) var notes: [Note] = []
  private(set) var state: LoadState = .idle
  private let repo: NotesRepository
  init(repo: NotesRepository) { self.repo = repo }
  func load() async {
    state = .loading
    do { notes = try await repo.fetch(); state = .loaded } catch { state = .failed(error.localizedDescription) }
  }
}

struct NotesView: View {
  @State private var model: NotesModel
  init(repo: NotesRepository) { _model = State(initialValue: NotesModel(repo: repo)) }
  var body: some View {
    List(model.notes) { NoteRow(note: $0) }
      .overlay { if case .loading = model.state { ProgressView() } }
      .task { await model.load() }          // cancelled when the view disappears
      .refreshable { await model.load() }
  }
}
```
iOS 15-16 fallback: `ObservableObject` + `@Published` + `@StateObject`.

| Rule | Detail |
|---|---|
| Small views, state at the lowest owner | `@State` local, `@Binding` for child edits, `@Environment` for shared |
| `NavigationStack` with typed path | `NavigationPath`/enum routes; avoid `NavigationView` |
| `.task(id:)` for async; no work in `body` | |
| Identity | `ForEach` with stable `Identifiable` ids |
| Accessibility | labels, traits, Dynamic Type (`.font(.body)`), `ViewThatFits`, minimum 44 pt targets |
| Design | semantic colors, SF Symbols, system materials; test the system design of the current OS |
| Previews | `#Preview` per state, dark mode, large text |

## Concurrency (Swift 6)

- UI types `@MainActor`; long work in `actor`s or `nonisolated async` functions; structured concurrency (`async let`, `TaskGroup`) over detached tasks.
- Data crossing isolation boundaries conforms to `Sendable` (value types preferred). Avoid `@unchecked Sendable` unless documented lock.
- `AsyncStream` to bridge delegates/callbacks; cancel in `onTermination`.
- Migration: turn on `SWIFT_STRICT_CONCURRENCY=complete` per target, fix warnings module by module.
- Combine remains for legacy; prefer async/await.

## Networking and persistence

URLSession async APIs with explicit timeouts, `Codable` with `JSONDecoder` strategies, retry with backoff, certificate pinning via `URLSessionDelegate` (native stack). SwiftData (iOS 17+) or Core Data for relational data (test migrations), Keychain Services for secrets (kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly), `UserDefaults` for settings only, `BGTaskScheduler` for background.

## Testing

| Layer | Tool |
|---|---|
| Unit | Swift Testing: `@Test func loads() async throws { #expect(model.notes.count == 2) }`, parameterized `@Test(arguments:)` |
| Legacy | XCTest still supported for UI tests and existing suites |
| UI | XCUITest with accessibility identifiers (`.accessibilityIdentifier("login")`) |
| Snapshot | swift-snapshot-testing (verify) |
| Concurrency | `await confirmation(...)`/expectations with timeouts |
Run on a device matrix: smallest iPhone, Pro Max, iPad with split view; dark mode; largest Dynamic Type; RTL; low power mode.

## Flutter-specific Swift

Plugin handlers: validate arguments, return `FlutterError` for failures, call `result` once on any thread (Flutter dispatches back to main), avoid retaining `FlutterViewController`. Platform views: `FlutterPlatformViewFactory`, keep creation cheap. Use `FlutterEngine` lifecycle observers to release resources.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| View doesn't update | mutating non-observed class | `@Observable`/`@Published`, main actor |
| "Publishing changes from background threads" | updates off main | `@MainActor` model |
| Infinite redraw | state change in `body` | move to `.task`/action |
| Memory growth | retain cycles in closures/delegates | `[weak self]`, weak delegate |
| Crash on iOS 16 with `@Observable` | availability | gate or use `ObservableObject` |
| Tests flaky with `Task.sleep` | real time | inject clock (`Clock` protocol) |

## Checklist

- [ ] Models `@MainActor`/Sendable-correct, no data-race warnings
- [ ] Views small, previews per state, Dynamic Type/dark checked
- [ ] Secrets in Keychain, network timeouts set
- [ ] Tests with Swift Testing + XCUITest identifiers
