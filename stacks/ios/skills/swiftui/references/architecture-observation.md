# SwiftUI architecture with Observation

Read when: structuring a SwiftUI app (state ownership, models, dependency injection, view composition) or migrating from ObservableObject. Targets Swift 6.x, iOS 17+ minimum deployment for Observation (iOS 18/26 notes inline); verify against Xcode 27 release notes.

## State tool chooser
| Need | Use |
|---|---|
| View-local value (toggle, text, sheet flag) | `@State private var` |
| View owns a reference model (created once) | `@State private var model = Model()` (class marked `@Observable`) |
| Receive model, need `$` bindings to its properties | `@Bindable var model` (or `@Bindable` local in body) |
| Receive model, read only | plain `let model: Model` / `var model` |
| App-wide service/model | `@Environment(Model.self) var model` + `.environment(model)` |
| Custom environment value (config, closures) | `@Entry var theme = Theme()` in `extension EnvironmentValues` |
| Two-way into parent's value | `@Binding` |
| Persisted small prefs | `@AppStorage`, `@SceneStorage` (per-scene restore) |
| Query SwiftData | `@Query` |
Do not use `@StateObject`/`@ObservedObject`/`@EnvironmentObject` in new code; `ObservableObject` only for pre-iOS 17 targets.

## Model
```swift
@MainActor @Observable
final class FeedModel {
    enum Phase { case idle, loading, loaded([Item]), failed(String) }
    private(set) var phase: Phase = .idle
    var query = ""
    private let repo: FeedRepository
    init(repo: FeedRepository) { self.repo = repo }

    var visible: [Item] {                      // derived: tracked automatically
        guard case .loaded(let items) = phase else { return [] }
        return query.isEmpty ? items : items.filter { $0.title.localizedStandardContains(query) }
    }
    func load() async {
        phase = .loading
        do { phase = .loaded(try await repo.fetch()) }
        catch is CancellationError { }                        // leave state; view went away
        catch { phase = .failed(error.localizedDescription) }
    }
}

struct FeedView: View {
    @State private var model: FeedModel
    init(repo: FeedRepository) { _model = State(initialValue: FeedModel(repo: repo)) }
    var body: some View {
        List(model.visible) { ItemRow(item: $0) }
            .searchable(text: $model.query)                 // @State model gives Bindable access to var properties
            .overlay { if case .loading = model.phase { ProgressView() } }
            .task { await model.load() }                    // auto-cancelled on disappear
            .refreshable { await model.load() }
    }
}
```
- Observation tracks only properties actually **read in `body`**: split large models, avoid reading everything. Mark non-UI properties `@ObservationIgnored`.
- `@State` model initialiser runs on every parent body evaluation in older toolchains' semantics: keep init cheap, no side effects in `init` (start work in `.task`).
- Views are value types: no logic that must persist; derive from model.
- Use enum `Phase` for loading/failed/loaded; invalid combinations unrepresentable.

## Dependency injection
```swift
protocol FeedRepository: Sendable { func fetch() async throws -> [Item] }
struct LiveFeedRepository: FeedRepository { let client: APIClient; func fetch() async throws -> [Item] { try await client.get("feed") } }

@main struct App: SwiftUI.App {
    @State private var session = Session()
    var body: some Scene { WindowGroup { RootView().environment(session) } }
}
extension EnvironmentValues { @Entry var feedRepository: any FeedRepository = LiveFeedRepository(client: .shared) }
```
- Constructor injection for models; `@Environment` for cross-cutting (session, theme, router). Previews/tests swap with `.environment(\.feedRepository, FakeRepo())`.
- No singletons with mutable state; singletons only for stateless factories.
- Third-party DI frameworks are optional: plain init injection plus a composition root (`AppEnvironment` struct) is enough.

## Project structure
```
App/            @main, AppEnvironment (composition root), RootView
Features/Feed/  FeedView, FeedModel, FeedRow, FeedRepository protocol
Core/Networking, Core/Persistence, Core/DesignSystem
Domain/         plain Sendable structs, no UIKit/SwiftUI
Tests/          mirrors Features
```
Split into local Swift packages when build times or ownership demand: `Domain`, `Data`, `DesignSystem`, `Feature*`; keep dependencies pointing inward. Use `public`/`package` access deliberately.

## View composition
- Extract subviews by meaning, not size; pass only needed values (`let item: Item`) so diffing stays cheap.
- `body` is pure and fast: no sorting/formatting loops (cache in model), no `Task {}` creation, no `print` side effects.
- Use `@ViewBuilder` closures for slots; `ViewModifier` for repeated styling; custom `ButtonStyle`/`LabelStyle`.
- `Identifiable` models with stable IDs (not array index) in `ForEach`.
- `.task(id: value)` re-runs when `value` changes (cancels previous).
- Conditional view modifiers by `if` change identity: prefer `.opacity`, `.disabled`, or `ViewThatFits`.

## Async and cancellation
`.task` handles lifetime. For user-triggered work store the `Task` handle in the model (`loadTask?.cancel()`), debounce search with `.task(id: query) { try? await Task.sleep(for: .milliseconds(300)); ... }` (cancel-aware: sleep throws on cancel).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Model recreated, state lost | `let model = Model()` in a view or `@State` in a child recreated by identity change | `@State` at the owner; stable `id` |
| View doesn't update | mutated non-observed property / `@ObservationIgnored` / reference swapped without observation | make property tracked; mutate on `@MainActor` |
| Whole screen redraws per keystroke | one model read broadly | split models; push reads down into subviews |
| `Binding` compile error on model property | missing `@Bindable` | `@Bindable var model` |
| Purple "Publishing changes from background threads" | UI-state model not `@MainActor` | annotate model |
| Preview crash | missing environment object | provide in `#Preview` |
| `onAppear` duplicates loads | multiple appearances | `.task` + idempotent load |

## Checklist
- [ ] `@Observable` + `@MainActor` models; no ObservableObject in new code
- [ ] Phase enum; no side effects in `init`/`body`
- [ ] Dependencies injected via init or `@Entry` environment; previews use fakes
- [ ] Stable IDs; derived state computed not duplicated
