# Retrofit + OkHttp production setup

Read when: building or fixing the HTTP layer with Retrofit 3.x / OkHttp 5.x and kotlinx.serialization (verify latest versions on Maven Central).

## Dependencies
```toml
retrofit = { module = "com.squareup.retrofit2:retrofit", version.ref = "retrofit" }
retrofit-kotlinx = { module = "com.squareup.retrofit2:converter-kotlinx-serialization", version.ref = "retrofit" }
okhttp-bom = { module = "com.squareup.okhttp3:okhttp-bom", version.ref = "okhttp" }
okhttp = { module = "com.squareup.okhttp3:okhttp" }
okhttp-logging = { module = "com.squareup.okhttp3:logging-interceptor" }
okhttp-mockwebserver = { module = "com.squareup.okhttp3:mockwebserver" }
```
`implementation(platform(libs.okhttp.bom))`; keep all OkHttp artifacts on one version.

## Client
```kotlin
@Provides @Singleton
fun okHttp(auth: AuthInterceptor, authenticator: TokenAuthenticator, @ApplicationContext ctx: Context): OkHttpClient =
    OkHttpClient.Builder()
        .connectTimeout(10, SECONDS).readTimeout(20, SECONDS).callTimeout(30, SECONDS)
        .cache(Cache(File(ctx.cacheDir, "http"), 10L * 1024 * 1024))
        .addInterceptor(auth)                       // adds Authorization, User-Agent, Accept-Language
        .authenticator(authenticator)               // reacts to 401
        .apply { if (BuildConfig.DEBUG) addInterceptor(HttpLoggingInterceptor().setLevel(BASIC).also { it.redactHeader("Authorization") }) }
        .build()

val json = Json { ignoreUnknownKeys = true; explicitNulls = false }
Retrofit.Builder().baseUrl("https://api.example.com/v1/").client(client)
    .addConverterFactory(json.asConverterFactory("application/json; charset=UTF-8".toMediaType())).build()
```
Base URL ends with `/`; relative paths in interfaces have no leading `/`.

## API interface
```kotlin
interface FeedApi {
    @GET("feed") suspend fun feed(@Query("cursor") cursor: String? = null, @Query("limit") limit: Int = 30): FeedPageDto
    @POST("items") suspend fun create(@Body body: CreateItemDto, @Header("Idempotency-Key") key: String): ItemDto
    @DELETE("items/{id}") suspend fun delete(@Path("id") id: String): Response<Unit>
}
@Serializable data class FeedPageDto(val items: List<ItemDto>, @SerialName("next_cursor") val nextCursor: String? = null)
```

## Token refresh (single flight)
```kotlin
class TokenAuthenticator @Inject constructor(private val store: TokenStore, private val refreshApi: Lazy<RefreshApi>) : Authenticator {
    private val lock = Any()
    override fun authenticate(route: Route?, response: Response): Request? {
        if (response.priorResponse != null) return null                       // already retried once
        synchronized(lock) {
            val current = store.accessToken()
            val used = response.request.header("Authorization")?.removePrefix("Bearer ")
            val token = if (current != null && current != used) current        // another thread refreshed
                        else runBlocking { runCatching { refreshApi.get().refresh(store.refreshToken()) }.getOrNull() }
                              ?.also(store::save)?.accessToken
            return token?.let { response.request.newBuilder().header("Authorization", "Bearer $it").build() }
                ?: run { store.clear(); null }                                // emits signed-out
        }
    }
}
```
Refresh API uses a **separate** OkHttpClient/Retrofit without the authenticator (avoid recursion). Tokens in encrypted storage (see Android security guidance); keep `TokenStore` in-memory cache to avoid disk reads per request.

## Error mapping
```kotlin
suspend fun <T> safeCall(block: suspend () -> T): Result<T> = try { Result.success(block()) }
catch (e: CancellationException) { throw e }
catch (e: HttpException) { Result.failure(when (e.code()) { 401 -> DataError.Unauthorized; 404 -> DataError.NotFound; 429 -> DataError.RateLimited(e.response()?.headers()?.get("Retry-After")?.toLongOrNull()); in 500..599 -> DataError.Server; else -> DataError.Http(e.code()) }) }
catch (e: IOException) { Result.failure(DataError.Network) }
catch (e: SerializationException) { Result.failure(DataError.Parse) }
```
Parse server error bodies (`e.response()?.errorBody()?.string()`) into a typed `ApiError` for field-level validation messages.

## Retries and caching
- Retry interceptor: only when `request.method in setOf("GET","HEAD","PUT","DELETE")` or has `Idempotency-Key`; backoff `min(2^n * 500ms, 8s) + jitter`; max 3.
- HTTP caching needs `Cache-Control`/`ETag` from server; force network for pull-to-refresh with `CacheControl.FORCE_NETWORK` header.
- Parallel same-request dedupe: share a `Deferred` per key in the repository (or rely on Room as truth).
- Offline writes: queue in Room + WorkManager (see background work skill) instead of retry loops.

## Security
```xml
<!-- res/xml/network_security_config.xml -->
<network-security-config>
  <base-config cleartextTrafficPermitted="false"/>
  <domain-config><domain includeSubdomains="true">api.example.com</domain>
    <pin-set expiration="2027-12-31"><pin digest="SHA-256">BASE64_PRIMARY==</pin><pin digest="SHA-256">BASE64_BACKUP==</pin></pin-set></domain-config>
  <debug-overrides><trust-anchors><certificates src="user"/></trust-anchors></debug-overrides>
</network-security-config>
```
Pins are placeholders: pin the **intermediate/SPKI** with a backup key; expiry guards against bricking. No `TrustManager` that accepts all, no `hostnameVerifier { _, _ -> true }`, ever. Don't ship API secrets in the APK (BuildConfig is readable): sensitive operations go through your backend; use App Check / Play Integrity for abuse control.

## Testing
```kotlin
val server = MockWebServer().apply { enqueue(MockResponse().setBody("""{"items":[]}""").addHeader("Content-Type","application/json")); start() }
val api = Retrofit.Builder().baseUrl(server.url("/")).addConverterFactory(...).build().create(FeedApi::class.java)
val r = api.feed(); assertEquals("/feed?limit=30", server.takeRequest().path)
```
OkHttp 5 MockWebServer artifact naming changed (`mockwebserver3`/`mockwebserver`): check the docs for your version (verify).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `IllegalArgumentException: baseUrl must end in /` | missing slash | add |
| `Unable to create converter` / `Serializer for class not found` | DTO missing `@Serializable` | annotate; apply serialization plugin |
| 401 loop | authenticator retries forever | stop on `priorResponse != null` |
| Parallel 401s refresh many times | no lock | synchronized single flight |
| `NetworkOnMainThreadException` | blocking call on main | use suspend API |
| Works in debug, fails in release | R8 stripped DTO/interface | consumer rules ship with Retrofit; keep annotated DTOs if using reflection converters |
| Hang at connect | no timeouts / IPv6 issues | set timeouts; test Wi-Fi + cellular |

## Checklist
- [ ] Single client; timeouts; logging off in release
- [ ] 401 refresh single-flight; sign-out path tested
- [ ] Errors mapped to sealed type; cancellation rethrown
- [ ] No cleartext; pins have backup + expiry (or none)
