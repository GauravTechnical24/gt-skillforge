# SwiftUI navigation, tabs, sheets and adaptive layout

Read when: building navigation (stack, split view, tabs), deep links/state restoration, modals, or iPad/resizable-window layouts. Targets iOS 18+/26+ APIs (verify availability against your minimum deployment).

## Navigation choices
| Situation | API |
|---|---|
| Drill-down on iPhone | `NavigationStack(path:)` with value-based `navigationDestination(for:)` |
| iPad/Mac/large layouts with sidebar | `NavigationSplitView` (2 or 3 columns) |
| Top-level sections | `TabView` with `Tab` (iOS 18+); `.tabViewStyle(.sidebarAdaptable)` becomes sidebar on iPad |
| Temporary task | `.sheet(item:)`, `.fullScreenCover`, `.popover` |
| Alerts/confirmations | `.alert`, `.confirmationDialog` |
Never nest `NavigationStack` inside another stack; one per tab.

## Router pattern
```swift
enum Route: Hashable { case detail(Item.ID), settings, profile(User.ID) }

@MainActor @Observable
final class Router {
    var path: [Route] = []
    var sheet: Sheet?
    func push(_ r: Route) { path.append(r) }
    func popToRoot() { path.removeAll() }
}

struct RootTab: View {
    @State private var router = Router()
    var body: some View {
        NavigationStack(path: $router.path) {
            FeedView()
                .navigationDestination(for: Route.self) { route in
                    switch route {
                    case .detail(let id): DetailView(id: id)
                    case .settings: SettingsView()
                    case .profile(let id): ProfileView(id: id)
                    }
                }
        }
        .environment(router)
        .sheet(item: $router.sheet) { SheetContent(sheet: $0) }
    }
}
```
- One `Route` type per stack; routes carry IDs (Hashable, Codable if you persist the path).
- Persist with `NavigationPath.CodableRepresentation` or `[Route]` Codable in `@SceneStorage`.
- Per-tab routers: each tab owns its router so tab switching preserves stacks.
- Programmatic pop: `path.removeLast()`; `@Environment(\.dismiss)` for sheets/pushed screens.

## Tabs
```swift
TabView(selection: $selected) {
    Tab("Feed", systemImage: "list.bullet", value: AppTab.feed) { FeedStack() }
    Tab("Search", systemImage: "magnifyingglass", value: AppTab.search, role: .search) { SearchStack() }
    TabSection("Library") { Tab("Saved", systemImage: "bookmark", value: AppTab.saved) { SavedStack() } }
}
.tabViewStyle(.sidebarAdaptable)
```
iOS 26 adds Liquid Glass tab bars with minimize-on-scroll (`.tabBarMinimizeBehavior(.onScrollDown)`) and bottom accessories (`tabViewBottomAccessory`): verify names in current docs before use.

## Split view
```swift
NavigationSplitView(columnVisibility: $vis, preferredCompactColumn: $compact) {
    List(items, selection: $selection) { Text($0.title).tag($0.id) }
} detail: {
    if let id = selection { DetailView(id: id) } else { ContentUnavailableView("Select an item", systemImage: "doc") }
}
```
Compact width collapses to a stack automatically; control which column shows with `preferredCompactColumn`. Persist `selection` (`@SceneStorage`).

## Deep links and universal links
```swift
.onOpenURL { url in if let route = Route(url: url) { router.popToRoot(); router.push(route) } }
.onContinueUserActivity(NSUserActivityTypeBrowsing) { act in ... }
```
- Associated domains entitlement `applinks:example.com` + `apple-app-site-association` JSON served over HTTPS (no redirects) at `/.well-known/`.
- Parse URLs in a pure, tested `Route(url:)`; validate IDs; require login before showing private routes (stash pending route, replay after auth).
- Test: `xcrun simctl openurl booted "https://example.com/item/42"`.

## Sheets and modals
- `sheet(item:)` with an `Identifiable` enum avoids multiple booleans. `presentationDetents([.medium, .large])`, `presentationDragIndicator`, `interactiveDismissDisabled(isDirty)` for unsaved forms.
- Sheets get their own `NavigationStack` if they navigate.
- Alerts driven by state; never present from `body`.

## Adaptive layout
| Need | Use |
|---|---|
| Layout switch by width | `@Environment(\.horizontalSizeClass)` (compact vs regular), or `ViewThatFits` |
| Grids that fill | `LazyVGrid(columns: [GridItem(.adaptive(minimum: 160))])` |
| Fit-or-scroll | `ViewThatFits(in: .horizontal) { HStack{..}; VStack{..} }` |
| Container-relative sizes | `containerRelativeFrame`, `GeometryReader` sparingly, `onGeometryChange` (iOS 18+) |
| Custom layout | `Layout` protocol |
| Readable width on iPad | `.frame(maxWidth: 700)` + center, or `.contentMargins` / `readableContentGuide` equivalents |
- Never branch on `UIDevice.current.userInterfaceIdiom`; windows are resizable on iPad (Stage Manager/windowed apps) and iOS 27 SDK requires scene lifecycle: avoid assuming full-screen and fixed orientation.
- Multiple windows: `WindowGroup(for: Item.ID.self)` + `openWindow(value:)`; handle state per scene (`@SceneStorage`).
- Keyboard: `.scrollDismissesKeyboard(.interactively)`, `@FocusState`, `.toolbar { ToolbarItemGroup(placement: .keyboard) }`.
- Safe areas: `.safeAreaInset(edge: .bottom)` for bars; `.ignoresSafeArea` only for backgrounds.
- Foldable iPhone layout is unconfirmed hardware: use size classes only and test the narrowest/widest window sizes.
- Pointer/keyboard on iPad: `.keyboardShortcut`, `.hoverEffect`, `.focusable`, context menus (`.contextMenu`).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Pushes twice / back stack corrupted | `NavigationLink(destination:)` + path mix | value-based links + `navigationDestination` |
| Destination not found warning | `navigationDestination` inside lazy container/List row | attach to stack root content |
| Tab resets on switch | stack created inside conditional | stable `Tab` content; per-tab router |
| Sheet re-presents | binding source changes | `sheet(item:)` with stable ID |
| Layout breaks in Split View | assumed width | size-class switch; test 1/3 split |
| Universal link opens Safari | AASA not fetched/mismatched | check Apple CDN fetch, Team ID.bundleID |

## Checklist
- [ ] Typed routes; one stack per tab; path persisted if required
- [ ] Deep link parser unit-tested; auth replay works
- [ ] iPad: split view, resizable window, keyboard shortcuts checked
- [ ] No device-idiom or fixed-size assumptions
