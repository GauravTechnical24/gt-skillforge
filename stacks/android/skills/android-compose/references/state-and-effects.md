# Compose state, effects and recomposition

Read when: designing screen state, ViewModel-to-UI wiring, side effects, or fixing excess recomposition. Targets Compose 1.12+/Material 3 1.5, Kotlin 2.4 (verify BOM at developer.android.com/jetpack/compose/bom).

## State ownership
| State kind | Holder | API |
|---|---|---|
| Screen/business state | ViewModel | `StateFlow<UiState>` -> `collectAsStateWithLifecycle()` |
| UI element state (scroll, text field focus, expanded) | composable or plain state-holder class | `rememberSaveable`, `rememberLazyListState()` |
| Complex UI logic (many fields, validation) | plain class `XState` + `rememberXState()` | survives recomposition, not process death unless Saver |
| Derived value | none stored | `derivedStateOf` (only when input changes more often than output) |

## Canonical screen
```kotlin
@Composable
fun FeedRoute(vm: FeedViewModel = hiltViewModel(), onOpen: (String) -> Unit) {
    val state by vm.state.collectAsStateWithLifecycle()
    FeedScreen(state = state, onRefresh = vm::refresh, onItemClick = onOpen)
}

@Composable
fun FeedScreen(state: FeedUiState, onRefresh: () -> Unit, onItemClick: (String) -> Unit, modifier: Modifier = Modifier) {
    when (state) {
        FeedUiState.Loading -> LoadingIndicator(modifier)
        is FeedUiState.Error -> ErrorPane(state.message, onRetry = onRefresh, modifier)
        is FeedUiState.Content -> LazyColumn(modifier) {
            items(state.items, key = { it.id }, contentType = { "row" }) { FeedRow(it, onItemClick) }
        }
    }
}

@Immutable data class FeedItem(val id: String, val title: String)
sealed interface FeedUiState {
    data object Loading : FeedUiState
    data class Error(val message: String) : FeedUiState
    data class Content(val items: List<FeedItem>) : FeedUiState
}
```
Route composable = wiring (ViewModel, navigation callbacks). Screen composable = pure, previewable, tested with fake state. `modifier` is the first optional parameter.

## One-off events
Model as state, consume, clear:
```kotlin
// ViewModel
private val _msg = MutableStateFlow<String?>(null)
fun messageShown() { _msg.value = null }
// UI
state.message?.let { m -> LaunchedEffect(m) { snackbar.showSnackbar(m); onMessageShown() } }
```
Channels only if events must never be dropped AND collected in `repeatOnLifecycle`; default to state.

## Effects
| Need | API |
|---|---|
| Suspend work keyed to a value | `LaunchedEffect(key)` |
| Launch from click handler | `rememberCoroutineScope()` |
| Register/unregister listener | `DisposableEffect(key) { ...; onDispose { } }` |
| Callback that changes but effect must not restart | `rememberUpdatedState(cb)` |
| Convert non-Compose state to State | `produceState`, `snapshotFlow` (reverse) |
| Run on every successful composition | `SideEffect` (publish to non-Compose code only) |

`LaunchedEffect(Unit)` is fine for run-once; a wrong key is the commonest bug (stale capture or restart loop).

## Recomposition control
- Compose compiler (Kotlin plugin) enables strong skipping by default: lambdas and unstable params are skippable; instability matters when instances differ by `equals`. Use `kotlinx.collections.immutable` or `@Immutable`/`@Stable` on domain classes from other modules, or a compiler stability config file (`stabilityConfigurationFiles`).
- Defer reads: `Modifier.graphicsLayer { alpha = a }`, `Modifier.offset { IntOffset(x, 0) }`, `drawBehind {}`; pass `() -> T` instead of `T` for fast-changing values.
- `remember(key) { expensive }`; never allocate collections/formatters in the body without `remember`.
- `LazyColumn`: stable `key`, `contentType`; hoist `rememberLazyListState`; no `Column(Modifier.verticalScroll)` for long data.
- Diagnose: Layout Inspector recomposition counts; `./gradlew assembleRelease -PcomposeCompilerReports=true` with `composeCompiler { reportsDestination = ...; metricsDestination = ... }`.

## Saving state
- `rememberSaveable` for primitives/Parcelable/Serializable; custom `Saver` otherwise.
- ViewModel survives config change; process death needs `SavedStateHandle` (`handle.getStateFlow("q", "")`).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Value stale inside effect/callback | captured old lambda | `rememberUpdatedState` or key the effect |
| Whole list recomposes per keystroke | text state read at screen root | read TextField state lower; `TextFieldState` (foundation) or hoist into a child |
| Snackbar shows twice after rotate | event kept in `SharedFlow` replay | state-consumed event pattern |
| `collectAsState` collects in background | non-lifecycle-aware | `collectAsStateWithLifecycle` |
| Preview crashes | ViewModel/Hilt in screen composable | previews on Screen composable with sample state |
| Animation janks | reading animated value in parent composition | read inside `graphicsLayer {}` / `drawBehind {}` |

## Checklist
- [ ] Route/Screen split; screen has `@Preview` per UiState
- [ ] No `ViewModel`, `Context`, `NavController` passed below the route
- [ ] Lists keyed; effects keyed; events consumed
- [ ] Release-build scroll checked with Macrobenchmark or Layout Inspector
