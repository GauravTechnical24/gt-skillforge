# Navigation 3

Read when: building navigation with `androidx.navigation3` (new apps) or migrating from Navigation Compose. Targets navigation3 1.2.x stable (2026-12), lifecycle-viewmodel-navigation3 (verify versions; APIs below follow developer.android.com/guide/navigation/navigation-3).

## Concepts
| Piece | Role |
|---|---|
| Key (`NavKey` or any type) | identifies a destination + its arguments |
| Back stack | your `SnapshotStateList<Any>` / `NavBackStack` (add = navigate, removeLastOrNull = back) |
| `entryProvider` | maps key -> `NavEntry` (composable content + metadata) |
| `NavEntryDecorator` | wraps entries (saveable state, ViewModel store) |
| `NavDisplay` | renders the back stack, animates, handles back |
| Scene / SceneStrategy | lays out one or more entries (single pane, dialog, list-detail) |

## Dependencies
```toml
androidx-navigation3-runtime = { module = "androidx.navigation3:navigation3-runtime", version.ref = "nav3" }
androidx-navigation3-ui = { module = "androidx.navigation3:navigation3-ui", version.ref = "nav3" }
androidx-lifecycle-viewmodel-navigation3 = { module = "androidx.lifecycle:lifecycle-viewmodel-navigation3", version.ref = "lifecycle" }
```
Serialization of keys needs the kotlinx.serialization plugin. Adaptive scenes: material3-adaptive navigation3 artifact (verify coordinates).

## Minimal app
```kotlin
@Serializable data object Feed : NavKey
@Serializable data class Detail(val id: String) : NavKey
@Serializable data object Settings : NavKey

@Composable
fun AppNav() {
    val backStack = rememberNavBackStack(Feed)           // survives config change and process death
    NavDisplay(
        backStack = backStack,
        onBack = { backStack.removeLastOrNull() },
        entryDecorators = listOf(
            rememberSaveableStateHolderNavEntryDecorator(),
            rememberViewModelStoreNavEntryDecorator(),   // ViewModels scoped to each entry
        ),
        entryProvider = entryProvider {
            entry<Feed> { FeedRoute(onOpen = { backStack.add(Detail(it)) }) }
            entry<Detail> { key -> DetailRoute(id = key.id, onBack = { backStack.removeLastOrNull() }) }
            entry<Settings> { SettingsRoute() }
        },
    )
}
```
- `hiltViewModel()` inside an entry works with the ViewModel store decorator; assisted: `hiltViewModel<DetailVm, DetailVm.Factory>(creationCallback = { it.create(key.id) })` (verify).
- Key classes must be serializable for `rememberNavBackStack`; non-serializable keys: use `remember { mutableStateListOf<Any>(...) }` and accept loss on process death.

## Top-level tabs with separate back stacks
Pattern (a "navigator" state holder): one `NavBackStack` per top-level key kept in a `LinkedHashMap`; the displayed list = concatenation (start tab root, then current tab's stack); switching tab changes the current key; back on a tab root returns to the start tab, then exits.
```kotlin
class Navigator(val start: NavKey) {
    val stacks = mutableStateMapOf(start to mutableStateListOf<NavKey>(start))
    var current by mutableStateOf(start)
    fun switch(tab: NavKey) { stacks.getOrPut(tab) { mutableStateListOf(tab) }; current = tab }
    fun push(k: NavKey) { stacks.getValue(current).add(k) }
    fun pop() { val s = stacks.getValue(current); if (s.size > 1) s.removeLastOrNull() else if (current != start) current = start }
    val visible: List<NavKey> get() = if (current == start) stacks.getValue(start) else stacks.getValue(start).take(1) + stacks.getValue(current)
}
```
Make it saveable with a custom `Saver` (or serialize with kotlinx). Google's `nav3-recipes` repo has complete tested versions (verify current recipe names).

## Scenes, dialogs, adaptive
- Dialog destination: put `DialogSceneStrategy` metadata on the entry: `entry<Confirm>(metadata = DialogSceneStrategy.dialog()) { ... }` and pass `sceneStrategy = remember { DialogSceneStrategy() }` to `NavDisplay` (verify exact API in your artifact version).
- List-detail: `ListDetailSceneStrategy` from the Material3 adaptive navigation3 artifact, entries tagged with `ListDetailSceneStrategy.listPane()` / `detailPane()` metadata; shows two panes at expanded width (verify).
- Custom: implement `SceneStrategy` for bespoke layouts (e.g. three-pane); chain strategies with `then`.
- Transitions: `NavDisplay(transitionSpec = ..., popTransitionSpec = ..., predictivePopTransitionSpec = ...)`; per-entry via metadata (`NavDisplay.transitionSpec {}`) (verify).

## Deep links
No built-in URI-to-key matcher assumed (verify current release notes): parse the `Intent` in the Activity (`onCreate`/`onNewIntent`), map `Uri` to a key list (validate and sanitize), then **build the back stack** (parent + child, so Back goes to the parent) and set it. Use `TaskStackBuilder` semantics manually. Keep the mapper a pure, unit-tested function `fun Uri.toKeys(): List<NavKey>?`.

## Migrating from Navigation Compose
| Nav 2 | Nav 3 |
|---|---|
| `NavHost` + `composable<T>` | `NavDisplay` + `entry<T>` |
| `navController.navigate(route)` | `backStack.add(key)` |
| `popBackStack()` | `backStack.removeLastOrNull()` |
| `toRoute<T>()` | the key instance is the argument |
| `popUpTo`/`launchSingleTop` | manipulate the list directly (`removeAll`, check last) |
| nested graph | grouped keys/sealed interface; per-tab stacks as above |
| `NavController` in tests | assert list contents |
Steps: type-safe routes first; convert one graph at a time; remove `NavController` from feature APIs (callbacks), then swap the host.

## Testing
```kotlin
val stack = mutableStateListOf<Any>(Feed); stack.add(Detail("1"))
assertEquals(Detail("1"), stack.last())
```
Compose tests render `AppNav` and click through; unit test `Uri.toKeys()` and tab navigator logic as plain JVM tests.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| ViewModel recreated on tab switch | entry left composition without decorator | add ViewModel store + saveable decorators |
| Crash on restore "serializer not found" | key lacks `@Serializable`/polymorphic registration | annotate; for sealed hierarchies register in `SavedStateConfiguration` (verify) |
| Back exits app from detail | `onBack` missing | provide `onBack` |
| Scroll position lost | saveable decorator missing | add `rememberSaveableStateHolderNavEntryDecorator()` |
| Double navigation on fast taps | list mutated twice | guard `if (backStack.last() != key)` |

## Checklist
- [ ] Keys `@Serializable`; back stack via `rememberNavBackStack`
- [ ] Decorators for state + ViewModel
- [ ] Deep-link mapper builds a parent stack and is tested
- [ ] No back-stack mutation from non-UI layers except through callbacks/state
