# ViewModel, Flow and repository patterns

Read when: structuring a feature end to end (ViewModel, use case, repository, mappers), error handling, offline-first sync. Targets Kotlin 2.4, kotlinx.coroutines 1.10+, lifecycle 2.11 (verify).

## Project layout (single module start, split when build time hurts)
```
app/            Application, MainActivity, nav graph, DI wiring
core/model      pure Kotlin domain models
core/data       repositories, DataSources interfaces
core/database   Room
core/network    Retrofit/Ktor
core/datastore  preferences
core/ui         design system, shared composables
feature/<name>  Route, Screen, ViewModel, UiState (depends on core/*, never on other features)
```
Dependency rule: feature -> core/data -> core/{database,network}; domain models in core/model have no Android imports. Use `api` only for types in a module's public signatures.

## ViewModel
```kotlin
@HiltViewModel
class FeedViewModel @Inject constructor(
    private val repo: FeedRepository,
    private val saved: SavedStateHandle,
) : ViewModel() {
    private val query = saved.getStateFlow("q", "")
    private val refreshing = MutableStateFlow(false)

    val state: StateFlow<FeedUiState> = combine(query, repo.observeFeed(), refreshing) { q, items, r ->
        FeedUiState.Content(items.filter { it.title.contains(q, true) }, refreshing = r) as FeedUiState
    }
        .catch { emit(FeedUiState.Error(it.toUserMessage())) }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), FeedUiState.Loading)

    fun refresh() = viewModelScope.launch {
        refreshing.value = true
        repo.refresh().onFailure { /* surface via message state */ }
        refreshing.value = false
    }
    fun onQuery(q: String) { saved["q"] = q }
}
```
- Expose immutable `StateFlow`; mutate only via functions. No `Context`, `View`, `NavController` in a ViewModel.
- Inject `CoroutineDispatcher`s via qualifiers (`@IoDispatcher`); `withContext(io)` inside data layer, ViewModel stays main-safe.
- `catch` upstream of `stateIn` ends the flow; for retry use `retryWhen` or model errors as values (`Result`/sealed) inside the repository.
- `viewModelScope.launch` + `try/catch`: rethrow `CancellationException`.

## Repository (single source of truth)
```kotlin
class FeedRepository @Inject constructor(
    private val dao: FeedDao, private val api: FeedApi, @IoDispatcher private val io: CoroutineDispatcher,
) {
    fun observeFeed(): Flow<List<FeedItem>> = dao.observeAll().map { rows -> rows.map(FeedEntity::toModel) }
    suspend fun refresh(): Result<Unit> = withContext(io) {
        runCatching {
            val remote = api.feed()
            dao.replaceAll(remote.map(FeedDto::toEntity))   // @Transaction
        }.onFailure { if (it is CancellationException) throw it }
    }
}
```
Mappers: `Dto -> Entity -> Model` as extension functions, three separate classes; never leak DTO/Entity into UI.

## Errors
| Layer | Representation |
|---|---|
| Network/DB | exceptions at the edge, caught in repository |
| Repository | `Result<T>` or sealed `DataError` (Network, Unauthorized, NotFound, Unknown) |
| ViewModel | maps to `UiText` (string res id + args), not raw `message` |
| UI | renders state; retry via lambda |
Never show `e.message` from exceptions to users; log with Timber/Crashlytics.

## Offline-first writes
- Write to Room first with `syncState = PENDING`; a WorkManager `CoroutineWorker` pushes pending rows with idempotency keys; on success mark `SYNCED`; on 4xx mark `FAILED` for UI.
- Reads: Room `Flow` only. Refresh = network -> transaction upsert. Conflict policy: server wins by `updatedAt`/version unless product says otherwise.
- Paging: Paging 3 with `RemoteMediator` when list is unbounded (verify current paging version, 3.5.x stable).

## Domain layer (use cases)
Add `class GetFeedUseCase @Inject constructor(...)` + `operator fun invoke()` only when it merges several repositories or logic is reused by 2+ ViewModels. Otherwise call repositories directly.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| State resets on rotation | `mutableStateOf` in composable | ViewModel/`rememberSaveable` |
| Flow collected twice / leak | `launch { flow.collect }` in `init` of Activity | `repeatOnLifecycle` or `collectAsStateWithLifecycle` |
| Stale UI after process death | transient ViewModel state only | `SavedStateHandle` for inputs/IDs |
| `StateFlow` doesn't emit | same instance mutated in place | copy data classes; immutable lists |
| Swallowed cancellation | `catch (e: Exception)` | rethrow `CancellationException` |
| Crash `ForegroundServiceStartNotAllowed` | start from background | WorkManager expedited or user-visible start |

## Checklist
- [ ] One `UiState`; loading/empty/error/content all modelled
- [ ] No Android framework types in ViewModel/repository signatures
- [ ] DTO/Entity/Model separated; mappers tested
- [ ] Dispatchers injected; fakes for tests
