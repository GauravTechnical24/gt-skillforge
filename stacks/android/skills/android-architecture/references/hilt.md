# Hilt dependency injection

Read when: setting up Hilt, scoping, providing network/DB/dispatchers, WorkManager and Compose integration, Hilt in tests. Targets Hilt/Dagger 2.5x with KSP, androidx.hilt 1.4 (verify).

## Setup (catalog + KSP)
```toml
[versions]
hilt = "2.57.2"            # verify latest Dagger/Hilt release
androidxHilt = "1.4.0"
[libraries]
hilt-android = { module = "com.google.dagger:hilt-android", version.ref = "hilt" }
hilt-compiler = { module = "com.google.dagger:hilt-android-compiler", version.ref = "hilt" }
hilt-testing = { module = "com.google.dagger:hilt-android-testing", version.ref = "hilt" }
androidx-hilt-navigation-compose = { module = "androidx.hilt:hilt-navigation-compose", version.ref = "androidxHilt" }
androidx-hilt-work = { module = "androidx.hilt:hilt-work", version.ref = "androidxHilt" }
androidx-hilt-compiler = { module = "androidx.hilt:hilt-compiler", version.ref = "androidxHilt" }
[plugins]
hilt = { id = "com.google.dagger.hilt.android", version.ref = "hilt" }
ksp = { id = "com.google.devtools.ksp", version.ref = "ksp" }
```
```kotlin
// module build.gradle.kts
plugins { alias(libs.plugins.hilt); alias(libs.plugins.ksp) }
dependencies { implementation(libs.hilt.android); ksp(libs.hilt.compiler) }
```
With AGP 9 built-in Kotlin, confirm your Hilt Gradle plugin version supports AGP 9 (verify release notes); use KSP, not kapt, for new code.

## Entry points
```kotlin
@HiltAndroidApp class App : Application(), Configuration.Provider {
    @Inject lateinit var workerFactory: HiltWorkerFactory
    override val workManagerConfiguration get() = Configuration.Builder().setWorkerFactory(workerFactory).build()
}
@AndroidEntryPoint class MainActivity : ComponentActivity()
```
Disable default WorkManager initializer in the manifest (`androidx.startup` provider `tools:node="remove"` for `WorkManagerInitializer`) when using the custom config.

## Modules
```kotlin
@Module @InstallIn(SingletonComponent::class)
object NetworkModule {
    @Provides @Singleton fun okHttp(): OkHttpClient = OkHttpClient.Builder().callTimeout(30, TimeUnit.SECONDS).build()
    @Provides @Singleton fun retrofit(client: OkHttpClient, json: Json): Retrofit = Retrofit.Builder()
        .baseUrl(BuildConfig.API_URL).client(client)
        .addConverterFactory(json.asConverterFactory("application/json".toMediaType())).build()
    @Provides fun feedApi(r: Retrofit): FeedApi = r.create(FeedApi::class.java)
}
@Module @InstallIn(SingletonComponent::class)
abstract class DataModule { @Binds abstract fun feedRepo(impl: FeedRepositoryImpl): FeedRepository }

@Qualifier @Retention(AnnotationRetention.BINARY) annotation class IoDispatcher
@Module @InstallIn(SingletonComponent::class)
object DispatchersModule { @Provides @IoDispatcher fun io(): CoroutineDispatcher = Dispatchers.IO }
```
`@Binds` for interface->impl (no code), `@Provides` for third-party/builders.

## Scope table
| Component | Scope | Lifetime | Use for |
|---|---|---|---|
| SingletonComponent | `@Singleton` | process | OkHttp, Room DB, repositories w/ shared cache |
| ActivityRetainedComponent | `@ActivityRetainedScoped` | survives rotation | rare |
| ViewModelComponent | `@ViewModelScoped` | ViewModel | per-screen helpers |
| ActivityComponent | `@ActivityScoped` | activity | UI-bound helpers (avoid) |
Don't scope without need: unscoped is the default and cheapest.

## Compose and ViewModel
- `hiltViewModel()` inside nav destinations (scoped to the back stack entry). With Navigation 3 use the entry-scoped ViewModel decorator (`rememberViewModelStoreNavEntryDecorator`) and `hiltViewModel()` inside the entry (verify).
- Runtime parameters: `@HiltViewModel(assistedFactory = X.Factory::class)` with `@AssistedInject`/`@AssistedFactory`; call `hiltViewModel<X, X.Factory> { it.create(id) }`. For simple IDs, read from `SavedStateHandle` (nav args) instead.
- Workers: `@HiltWorker class SyncWorker @AssistedInject constructor(@Assisted ctx: Context, @Assisted p: WorkerParameters, repo: FeedRepository) : CoroutineWorker(ctx, p)`.

## Testing
```kotlin
@HiltAndroidTest @RunWith(AndroidJUnit4::class)
class FeedScreenTest {
    @get:Rule(order = 0) val hilt = HiltAndroidRule(this)
    @get:Rule(order = 1) val compose = createAndroidComposeRule<HiltTestActivity>()
    @Before fun init() = hilt.inject()
}
@Module @TestInstallIn(components = [SingletonComponent::class], replaces = [DataModule::class])
abstract class FakeDataModule { @Binds abstract fun repo(f: FakeFeedRepository): FeedRepository }
```
Use `HiltTestApplication` through a custom `AndroidJUnitRunner` (`testInstrumentationRunner`). Unit tests need no Hilt: construct with fakes.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `[Dagger/MissingBinding]` | interface not bound / wrong component | add `@Binds`/`@Provides`; check `@InstallIn` |
| `Hilt Activity must be attached to @HiltAndroidApp` | test app not set | custom runner returning `HiltTestApplication` |
| Worker crashes "no constructor" | default factory used | custom `Configuration.Provider` + remove initializer |
| Long build / stale generated code | kapt | migrate to KSP |
| Singleton holds Activity | injected Context type | use `@ApplicationContext` |
| Duplicate bindings in multi-module | same module in two places | one owner per binding |

## Checklist
- [ ] KSP, not kapt; one `@HiltAndroidApp`
- [ ] Constructor injection; modules minimal, `@Binds` over `@Provides`
- [ ] Dispatchers/clock injected for tests
- [ ] `@TestInstallIn` replaces network/DB in instrumented tests
