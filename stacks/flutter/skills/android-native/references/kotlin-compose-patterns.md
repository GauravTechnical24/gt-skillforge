# Kotlin and Jetpack Compose patterns (native Android code)

Read when: writing native Kotlin/Compose screens, plugin native code, ViewModels, coroutines/Flow, Hilt/Koin, or adaptive Compose layouts.
Targets: Kotlin 2.4.x, Compose BOM (verify latest, 2026.12.00 seen), AGP 9. Sources: developer.android.com/develop/ui/compose, /topic/architecture (verify).

## Architecture

```
ui/ (composables, ViewModel, UiState)  →  domain/ (use cases, optional)  →  data/ (repository, sources)
```
One-way data flow: events up, state down.

```kotlin
data class NotesUiState(val items: List<Note> = emptyList(), val loading: Boolean = true, val error: String? = null)

@HiltViewModel
class NotesViewModel @Inject constructor(private val repo: NotesRepository) : ViewModel() {
  private val _state = MutableStateFlow(NotesUiState())
  val state: StateFlow<NotesUiState> = _state.asStateFlow()
  init { viewModelScope.launch { repo.observe().catch { e -> _state.update { it.copy(error = e.message, loading = false) } }
      .collect { list -> _state.update { it.copy(items = list, loading = false) } } } }
  fun add(title: String) = viewModelScope.launch { repo.add(title) }
}

@Composable
fun NotesScreen(vm: NotesViewModel = hiltViewModel(), onOpen: (Long) -> Unit) {
  val state by vm.state.collectAsStateWithLifecycle()
  NotesContent(state, onAdd = vm::add, onOpen = onOpen)
}
@Composable
private fun NotesContent(state: NotesUiState, onAdd: (String) -> Unit, onOpen: (Long) -> Unit) { /* stateless */ }
```

## Compose rules

| Rule | Detail |
|---|---|
| Stateless content + stateful screen | previews and tests use the content composable |
| Hoist state; pass lambdas | no ViewModel passed down the tree |
| `remember`/`rememberSaveable` | local UI state; saveable for config/process death |
| `derivedStateOf` | only when output changes less often than input |
| Lazy lists | `key = { it.id }`, `contentType`; avoid nested scrollables of same direction |
| Side effects | `LaunchedEffect(key)`, `DisposableEffect`, `rememberUpdatedState`; never launch coroutines in composition body |
| Stability | immutable data classes, `kotlinx.collections.immutable` or strong skipping (default in Kotlin 2.x compiler; verify); check compose compiler reports |
| Modifiers | caller-provided `modifier: Modifier = Modifier` first optional param |
| Theming | Material 3 `MaterialTheme` colorScheme/typography, dynamic color on Android 12+ |
| Navigation | typed routes: Navigation Compose with `@Serializable` routes or Navigation 3 (verify current stable) |
| Previews | one `@Preview` per state, plus font scale/dark/large width |

## Coroutines and Flow

- `viewModelScope` for UI work; `Dispatchers.IO` for blocking IO inside repositories (inject dispatchers for tests); `flowOn`.
- Expose `StateFlow` for state, `SharedFlow`/`Channel` for one-off events (or model events as state and consume).
- `stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), initial)` for derived flows.
- Structured concurrency: no `GlobalScope`; cancel cooperatively; `supervisorScope` for independent children.
- Test with `kotlinx-coroutines-test` (`runTest`, `StandardTestDispatcher`) and Turbine.

## Dependency injection

Hilt (`@HiltAndroidApp`, KSP not kapt) for apps; Koin acceptable; manual constructor injection for plugin code. In Flutter plugin code avoid heavy DI: pass dependencies via the plugin binding.

## Adaptive layouts

```kotlin
val windowSizeClass = currentWindowAdaptiveInfo().windowSizeClass
NavigationSuiteScaffold(navigationSuiteItems = { /* items */ }) {
  ListDetailPaneScaffold(/* list + detail panes */)
}
```
Design for compact/medium/expanded; handle foldable posture with `WindowInfoTracker`; at targetSdk 37 do not lock orientation.

## Data and storage

Room (KSP) for SQL with migrations tested (`MigrationTestHelper`), DataStore for prefs, WorkManager for background, Retrofit/OkHttp or Ktor for network with timeouts and certificate pinning via `CertificatePinner` (native stack only).

## Testing

| Layer | Tool |
|---|---|
| ViewModel/domain | JUnit5/4, MockK, Turbine, `runTest` |
| Compose UI | `createComposeRule()` (v2 APIs default since Compose 1.11 per the existing skill notes), semantics finders, screenshot tests (Roborazzi/Paparazzi, verify) |
| Instrumented | AndroidX Test, `connectedDebugAndroidTest`, Gradle managed devices |
| Accessibility | `ComposeTestRule` + `enableAccessibilityChecks()` (verify) |

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Recomposition storms | unstable params, lambdas capturing changing state | stable models, `remember` lambdas, compiler reports |
| State lost on rotation | `remember` instead of `rememberSaveable`/ViewModel | move state |
| Flow collected while backgrounded | `collectAsState` | `collectAsStateWithLifecycle` |
| Crash `IllegalStateException: ViewModelStore` | wrong owner in Flutter-embedded fragment | use correct ViewModelStoreOwner |
| KSP/Hilt build errors with AGP 9 | outdated plugin versions | align KSP/Hilt with Kotlin 2.4 |

## Checklist

- [ ] Stateless content composables with previews per state
- [ ] State from ViewModel via lifecycle-aware collection
- [ ] Dispatchers injected; coroutine tests with Turbine
- [ ] Adaptive layouts; no orientation locks
