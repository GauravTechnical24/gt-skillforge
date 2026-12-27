# Android test recipes

Read when: writing ViewModel/repository/Compose/Room/worker tests, configuring test dependencies, or CI test execution. Targets JUnit4/5, MockK 1.14+, Turbine 1.2+, coroutines-test 1.10+, Compose UI test (BOM) (verify versions).

## Dependencies
```kotlin
testImplementation(libs.junit); testImplementation(libs.mockk); testImplementation(libs.turbine)
testImplementation(libs.kotlinx.coroutines.test); testImplementation(libs.robolectric)   // only if Android classes needed
androidTestImplementation(platform(libs.androidx.compose.bom)); androidTestImplementation(libs.androidx.compose.ui.test.junit4)
debugImplementation(libs.androidx.compose.ui.test.manifest)
androidTestImplementation(libs.androidx.test.ext.junit); androidTestImplementation(libs.androidx.test.runner)
testOptions { unitTests { isIncludeAndroidResources = true; isReturnDefaultValues = false } }
```

## Rules
- Prefer **fakes** (in-memory implementations of repository interfaces) over mocks; MockK only for third-party edges.
- Inject `CoroutineDispatcher`/`Clock`; tests use `StandardTestDispatcher` + `runTest`, `advanceUntilIdle()`.
- Test behavior (state emitted), not calls.

## Main dispatcher rule
```kotlin
class MainDispatcherRule(private val d: TestDispatcher = UnconfinedTestDispatcher()) : TestWatcher() {
    override fun starting(description: Description) = Dispatchers.setMain(d)
    override fun finished(description: Description) = Dispatchers.resetMain()
}
```
`stateIn(WhileSubscribed)` flows need an active collector: in tests `backgroundScope.launch { vm.state.collect {} }` or use Turbine's `test {}`.

## ViewModel with Turbine
```kotlin
@Test fun refresh_failure_showsError() = runTest {
    val repo = FakeFeedRepository().apply { failNext = IOException() }
    val vm = FeedViewModel(repo, SavedStateHandle())
    vm.state.test {
        assertEquals(FeedUiState.Loading, awaitItem())
        vm.refresh()
        assertIs<FeedUiState.Error>(expectMostRecentItem())
    }
}
```
Cover loading, success, empty, error, retry, cancellation, restored `SavedStateHandle("q" to "abc")`.

## Compose UI
```kotlin
@get:Rule val rule = createComposeRule()
@Test fun showsRetryOnError() {
    var retried = false
    rule.setContent { AppTheme { FeedScreen(FeedUiState.Error("x"), onRefresh = { retried = true }, onItemClick = {}) } }
    rule.onNodeWithText("Retry").assertIsDisplayed().performClick()
    assertTrue(retried)
}
```
- Test the stateless Screen with sample state; whole-app tests are few and use `createAndroidComposeRule<MainActivity>()` + Hilt.
- Wait: `rule.waitUntil { ... }` / `waitUntilAtLeastOneExists(hasText(..))`; avoid `Thread.sleep`. Idling resources only for non-Compose async.
- Lazy lists: `onNodeWithTag("list").performScrollToNode(hasText("Item 90"))`.
- Merged vs unmerged tree: `onNode(..., useUnmergedTree = true)` when asserting child semantics inside merged parents.
- Semantics debugging: `rule.onRoot().printToLog("TAG")`.
- Accessibility checks in Compose tests: enable with `rule.enableAccessibilityChecks()` (verify availability).

## Room
```kotlin
val db = Room.inMemoryDatabaseBuilder(ctx, AppDb::class.java).allowMainThreadQueries().build()  // test only
```
Migration tests: `MigrationTestHelper(instrumentation, AppDb::class.java)` + `createDatabase(name, v)` / `runMigrationsAndValidate(name, v+1, true, migration)` with exported schemas. DAO tests run on-device or Robolectric.

## WorkManager
```kotlin
val worker = TestListenableWorkerBuilder<SyncWorker>(ctx).setWorkerFactory(testFactory).build()
assertEquals(ListenableWorker.Result.success(), worker.doWork())
// scheduling/constraints: WorkManagerTestInitHelper.initializeTestWorkManager(ctx); testDriver.setAllConstraintsMet(id)
```

## Networking
MockWebServer (OkHttp) with real Retrofit/Ktor client: assert request path/headers; enqueue 200/401/500/timeouts (`SocketPolicy.NO_RESPONSE`). Ktor: `MockEngine`.

## Screenshot tests
Compose Preview Screenshot Testing (`com.android.compose.screenshot` plugin, experimental: verify) or Paparazzi/Roborazzi (JVM, no device). Generate per font scale/dark/locale/window size; store references in git (LFS if large); review diffs in PRs.

## Instrumented infrastructure
- Gradle Managed Devices: `testOptions { managedDevices { localDevices { create("pixel8api35") { device="Pixel 8"; apiLevel=35; systemImageSource="aosp-atd" } } } }` then `./gradlew pixel8api35DebugAndroidTest`.
- Orchestrator + `clearPackageData`, disable animations (`testOptions.animationsDisabled = true`).
- Sharding on CI; flaky quarantine tag; retry only at job level with a flaky report.
- Firebase Test Lab or CI emulators (api-level matrix: min, latest, one tablet/foldable).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `Module with the Main dispatcher had failed to initialize` | no `setMain` | `MainDispatcherRule` |
| Test hangs | collecting never-ending flow in `runTest` | `backgroundScope`, `cancelAndIgnoreRemainingEvents()` |
| `No compose hierarchies found` | `ui-test-manifest` missing | `debugImplementation` it |
| Flaky Compose test | animations/async | disable animations, `waitUntil`, `mainClock.autoAdvance` |
| Robolectric slow | whole suite on it | keep pure JVM unit tests pure |
| `Real` Dispatchers.IO in repo | not injected | inject dispatcher |

## Checklist
- [ ] Fakes for repos; dispatcher rule; Turbine for flows
- [ ] Screen tests on stateless composables; few end-to-end
- [ ] Migration tests exist for every schema bump
- [ ] CI runs unit + managed-device tests + lint
