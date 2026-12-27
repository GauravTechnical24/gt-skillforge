# Ktor client on Android (and KMP)

Read when: using Ktor Client 3.x instead of Retrofit, sharing networking code across Kotlin Multiplatform targets, streaming or WebSockets (verify Ktor version on ktor.io).

## Dependencies
```toml
ktor-bom = { module = "io.ktor:ktor-bom", version.ref = "ktor" }
ktor-client-core = { module = "io.ktor:ktor-client-core" }
ktor-client-okhttp = { module = "io.ktor:ktor-client-okhttp" }          # Android engine
ktor-client-content-negotiation = { module = "io.ktor:ktor-client-content-negotiation" }
ktor-serialization-json = { module = "io.ktor:ktor-serialization-kotlinx-json" }
ktor-client-auth = { module = "io.ktor:ktor-client-auth" }
ktor-client-logging = { module = "io.ktor:ktor-client-logging" }
ktor-client-mock = { module = "io.ktor:ktor-client-mock" }
```
Engine choice: OkHttp on Android (HTTP/2, pooling, same stack as Coil), CIO for pure JVM/desktop, Darwin on iOS (KMP).

## Client
```kotlin
fun httpClient(engine: HttpClientEngine, tokens: TokenStore, json: Json) = HttpClient(engine) {
    expectSuccess = true                                    // non-2xx -> ResponseException
    install(ContentNegotiation) { json(json) }
    install(HttpTimeout) { connectTimeoutMillis = 10_000; requestTimeoutMillis = 30_000; socketTimeoutMillis = 20_000 }
    install(HttpRequestRetry) { retryOnServerErrors(maxRetries = 3); exponentialDelay(); retryIf { req, resp -> req.method == HttpMethod.Get && resp.status == HttpStatusCode.TooManyRequests } }
    install(Auth) {
        bearer {
            loadTokens { tokens.load()?.let { BearerTokens(it.access, it.refresh) } }
            refreshTokens {
                val r: TokenDto = client.post("auth/refresh") { markAsRefreshTokenRequest(); setBody(RefreshDto(oldTokens?.refreshToken!!)) }.body()
                tokens.save(r); BearerTokens(r.access, r.refresh)
            }
            sendWithoutRequest { it.url.host == "api.example.com" }   // never send tokens to other hosts
        }
    }
    install(Logging) { level = if (BuildConfig.DEBUG) LogLevel.INFO else LogLevel.NONE; sanitizeHeader { it == HttpHeaders.Authorization } }
    defaultRequest { url("https://api.example.com/v1/"); header("Accept-Language", Locale.getDefault().toLanguageTag()) }
}
```
Provide as singleton; call `client.close()` only on app shutdown (not per request). `HttpRequestRetry` retries non-idempotent POSTs only if you opt in (`retryIf`): add `Idempotency-Key`.

## Usage
```kotlin
class FeedRemote(private val c: HttpClient) {
    suspend fun feed(cursor: String?): FeedPageDto = c.get("feed") { parameter("cursor", cursor) }.body()
    suspend fun create(b: CreateItemDto, key: String): ItemDto = c.post("items") { header("Idempotency-Key", key); contentType(ContentType.Application.Json); setBody(b) }.body()
}
```
Error mapping mirrors Retrofit: catch `ClientRequestException` (4xx), `ServerResponseException` (5xx), `HttpRequestTimeoutException`, `IOException`, `SerializationException`; rethrow `CancellationException`.

## Streaming and downloads
```kotlin
c.prepareGet(url).execute { resp ->
    file.outputStream().buffered().use { out -> resp.bodyAsChannel().copyTo(out) }
}
```
(`ByteReadChannel.copyTo(OutputStream)` is in `io.ktor.utils.io.jvm.javaio`; channel APIs shifted across Ktor 3 releases: verify imports.) Run long downloads in WorkManager with `setForeground`.

## WebSockets / SSE
`install(WebSockets) { pingIntervalMillis = 20_000 }`; `client.webSocket(url) { for (f in incoming) ... }`; wrap in a `callbackFlow`/`flow` with reconnect (backoff) in the repository and cancel on lifecycle (`WhileSubscribed`). SSE plugin: `install(SSE)` (verify).

## Testing with MockEngine
```kotlin
val engine = MockEngine { req -> respond("""{"items":[]}""", HttpStatusCode.OK, headersOf(HttpHeaders.ContentType, "application/json")) }
val remote = FeedRemote(httpClient(engine, fakeTokens, json))
```
Assert `engine.requestHistory`; return 401 then 200 to test refresh.

## Retrofit vs Ktor
| Factor | Retrofit | Ktor |
|---|---|---|
| Android only | simplest, most docs | fine |
| KMP shared data layer | no | yes |
| Interface-declared API | yes (annotations) | hand-written calls |
| Plugins (auth, retry, logging) | OkHttp interceptors | built-in plugins |
| Binary size | smaller | larger |

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Tokens sent to third-party hosts | `sendWithoutRequest { true }` | restrict to your host |
| Refresh loops | refresh request goes through Auth | `markAsRefreshTokenRequest()` |
| Response body consumed twice | `body()` after `bodyAsText()` | read once |
| `NoTransformationFoundException` | missing content type/ContentNegotiation | install plugin; server sends JSON header |
| Memory growth | new `HttpClient` per call | singleton |
| ClassNotFound in release | missing serializer | `@Serializable` + R8 default rules |

## Checklist
- [ ] Singleton client with timeouts, retries only for idempotent calls
- [ ] Auth limited to own host; refresh marked
- [ ] Logging sanitized and off in release
- [ ] MockEngine tests incl. 401, 429, malformed JSON
