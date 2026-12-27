---
name: android-networking
description: Use for Android HTTP and API clients: Retrofit/OkHttp or Ktor, kotlinx.serialization, auth interceptors, token refresh, caching, retries, error mapping, certificate pinning, network tests.
---

# Android networking

## Quick rules
- One `OkHttpClient` per process (DI singleton); share connection pool via `newBuilder()` for variants.
- Set `connectTimeout`, `readTimeout`, `callTimeout` explicitly; no infinite defaults for user-facing calls.
- JSON with kotlinx.serialization (`ignoreUnknownKeys = true`, `explicitNulls = false`, `coerceInputValues` only when intended); DTOs separate from domain models.
- `suspend` API methods return DTOs (or `Response<T>` when status matters); map failures to a sealed `DataError` in the repository, never leak `HttpException`/`IOException` to the UI.
- Always rethrow `CancellationException`; wrap only `IOException`, `HttpException`/`ResponseException`, `SerializationException`.
- Auth: interceptor adds the token; an `Authenticator` (OkHttp) or Ktor `Auth { bearer { refreshTokens } }` handles 401 refresh with a single-flight lock; failed refresh -> sign out via a session flow.
- Retry only idempotent requests (GET/PUT/DELETE, or POST with an `Idempotency-Key`); exponential backoff + jitter; honor `Retry-After`; never retry on 4xx except 408/429.
- HTTPS only: Network Security Config forbids cleartext; debug-only user CA trust in `debug` source set.
- Logging: `HttpLoggingInterceptor` only in debug, level BASIC/HEADERS with `redactHeader("Authorization")`; never BODY in release.
- Cache: OkHttp `Cache(dir, 10 MB)` for GET with correct server headers; app-level caching belongs in Room (offline-first), not OkHttp.
- Connectivity: don't pre-check `ConnectivityManager` to decide success; try the call, handle failure; use `NetworkCallback` for UI banners and WorkManager `NetworkType` constraints for deferrable sync.
- Large transfers: WorkManager + streaming (`ResponseBody.source()`), resume with `Range`; no whole-file in memory.
- Pinning: prefer a managed CA/Network Security Config `<pin-set>` with a backup pin and expiration; pinning leaf certs without rotation plan bricks apps.
- Testing: MockWebServer or Ktor `MockEngine`; test 200/401/429/500/timeout/malformed JSON.

## Decision table
| Need | Choice |
|---|---|
| Android-only, mature, many examples | Retrofit + OkHttp |
| Kotlin Multiplatform or custom plugins | Ktor client (OkHttp engine on Android) |
| GraphQL | Apollo Kotlin |
| Images | Coil 3 (own `ImageLoader` sharing the OkHttp client) |
| WebSockets/SSE | OkHttp `WebSocket`/`EventSource` or Ktor websockets |

## References
| File | Read when |
|---|---|
| `references/retrofit-okhttp.md` | Retrofit/OkHttp setup, interceptors, authenticator, caching, error mapping, pinning, tests |
| `references/ktor-client.md` | Ktor client setup, plugins, auth refresh, retries, streaming, MockEngine, KMP notes |
