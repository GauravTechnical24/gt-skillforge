---
name: kotlin-coroutines
description: Use when writing Kotlin coroutines and Flow: structured concurrency, dispatchers, cancellation, exceptions, StateFlow/SharedFlow, channels, testing with runTest and Android/server usage.
---
# Kotlin coroutines and Flow

## Structured concurrency
- Every coroutine runs in a `CoroutineScope` tied to a lifecycle (ViewModel `viewModelScope`, request scope, application scope you own). **Never `GlobalScope`.** Create long-lived scopes with a `SupervisorJob` and cancel them on shutdown.
- `coroutineScope { }` for parallel decomposition where any failure cancels siblings; `supervisorScope { }` when children are independent.
```kotlin
suspend fun load(): Page = coroutineScope {
    val user = async { api.user() }
    val feed = async { api.feed() }
    Page(user.await(), feed.await())
}
```
- `launch` = fire-and-forget (exceptions propagate to parent); `async` = result via `await()`.

## Dispatchers
- Inject dispatchers (`class Repo(private val io: CoroutineDispatcher = Dispatchers.IO)`) for testability. `Dispatchers.Default` = CPU; `IO` = blocking I/O; `Main` = UI. Use `limitedParallelism(n)` to cap a resource.
- Suspend functions should be **main-safe**: a suspend function does its own `withContext(io)`; callers never need to know.
- Never block (`Thread.sleep`, blocking JDBC) on `Default`/`Main`.

## Cancellation and errors
- Cancellation is cooperative: long loops call `ensureActive()`/`yield()`; suspend library calls check automatically.
- **Never swallow `CancellationException`**: if you `catch (e: Exception)` rethrow it (or catch narrower types). Use `try { } finally { withContext(NonCancellable) { cleanup() } }` for required cleanup.
- Exceptions in `launch` go to the parent/`CoroutineExceptionHandler`; in `async` they surface at `await()`. Wrap `await` with try/catch where you handle it.
- `withTimeout`/`withTimeoutOrNull` for deadlines; retry with exponential backoff and a cap.

## Flow
- Cold `Flow` for streams; operators `map`, `filter`, `debounce`, `distinctUntilChanged`, `flatMapLatest`, `combine`, `catch`, `onEach`, `flowOn(dispatcher)` (changes upstream only).
- Hot state: `StateFlow` (current value, conflated, always has a value) for UI state; `SharedFlow` for events (configure `replay`/`extraBufferCapacity`); expose read-only (`asStateFlow()`), mutate privately.
- Convert cold to hot with `stateIn(scope, SharingStarted.WhileSubscribed(5_000), initial)`.
- Android UI: collect with `collectAsStateWithLifecycle()` (Compose) or `repeatOnLifecycle(STARTED)`; never collect in `onCreate` without lifecycle awareness.
- Prefer `Flow` + operators over manual channels; use `Channel` for one-to-one hand-off with back-pressure; close it from the producer.

## Shared state
Prefer confinement (single coroutine owns state), `Mutex` (`withLock`) or atomic types; never `synchronized` around suspend calls.

## Testing (kotlinx-coroutines-test)
```kotlin
@Test fun loads() = runTest {
    val repo = FakeRepo()
    val vm = FeedViewModel(repo, UnconfinedTestDispatcher(testScheduler))
    advanceUntilIdle()
    assertEquals(Loaded(items), vm.state.value)
}
```
`runTest` skips delays (virtual time); inject `StandardTestDispatcher`/`UnconfinedTestDispatcher`; replace `Dispatchers.Main` with `Dispatchers.setMain`; test Flows with Turbine (`flow.test { awaitItem() }`).

## Smells
`runBlocking` in production code (except `main`/tests) · `GlobalScope.launch` · catching `Exception` around suspend calls · `async { }.await()` immediately · hard-coded `Dispatchers.IO` · unbounded `launch` per item without a limit.
