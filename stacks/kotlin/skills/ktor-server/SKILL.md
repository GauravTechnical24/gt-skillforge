---
name: ktor-server
description: Use when building Kotlin servers with Ktor: routing, plugins, content negotiation, authentication, status pages, databases (Exposed/JDBC), configuration, testing and deployment.
---
# Ktor server

Check `build.gradle.kts`/the catalog for the Ktor major version and follow its docs; plugin names and some APIs differ between majors. Ktor is coroutine-native: handlers are `suspend`.

## Skeleton
```kotlin
fun main(args: Array<String>) = EngineMain.main(args)   // application.conf / application.yaml

fun Application.module() {
    install(ContentNegotiation) { json() }
    install(StatusPages) {
        exception<NotFoundException> { call, e -> call.respond(HttpStatusCode.NotFound, ApiError("not_found", e.message)) }
        exception<Throwable> { call, e -> call.application.log.error("unhandled", e); call.respond(HttpStatusCode.InternalServerError, ApiError("internal", "Unexpected error")) }
    }
    install(Authentication) { jwt("auth") { /* verifier, validate { } */ } }
    routing { itemRoutes(get<ItemService>()) }
}

fun Route.itemRoutes(svc: ItemService) = route("/items") {
    authenticate("auth") {
        get("{id}") { call.respond(svc.get(call.parameters["id"]!!.toLong())) }
        post { val body = call.receive<CreateItem>(); call.respond(HttpStatusCode.Created, svc.create(body)) }
    }
}
```
Organize by feature: one `Route.xRoutes()` extension per feature, services constructed outside and injected (Koin, Kodein, or manual constructor wiring). Avoid business logic in route lambdas.

## Plugins to know
`ContentNegotiation` (kotlinx.serialization JSON), `StatusPages` (error mapping), `Authentication` (JWT/OAuth/session), `CORS` (explicit hosts), `CallLogging` (+ MDC call id), `RequestValidation`, `DefaultHeaders`, `Compression`, `RateLimit`, `ForwardedHeaders`/`XForwardedHeaders` (only behind a trusted proxy), `Sessions`, `Resources` (typed routes), `OpenAPI/Swagger`, metrics (Micrometer).

## Validation and errors
- DTOs are `@Serializable` data classes; validate after `receive` (`RequestValidation` or `require`). Return a consistent error body; map domain errors in `StatusPages`. Limit request size. Never echo exception messages from the DB.
- `call.receive` throws `BadRequestException` on malformed JSON: map to 400.

## Data
- **Exposed** (DSL/DAO) with `newSuspendedTransaction(Dispatchers.IO)` or plain JDBC with HikariCP on `Dispatchers.IO`; migrations with Flyway/Liquibase run at startup in dev only or as a release step in prod. Parameterized queries; connection pool sized to DB limits.
- Do not block event-loop threads with JDBC; confine blocking calls to `Dispatchers.IO` (or limitedParallelism).

## Config and security
`application.yaml` with `${ENV_VAR}` substitution; secrets from env/secret manager. JWT: verify issuer, audience, expiry; short-lived tokens. HTTPS terminates at the proxy; set trusted forwarded headers deliberately. Authorize per resource, not only per route.

## Testing
```kotlin
@Test fun getsItem() = testApplication {
    application { module() }
    val res = client.get("/items/1") { bearerAuth(token) }
    assertEquals(HttpStatusCode.OK, res.status)
}
```
`testApplication` runs the app in-process; override dependencies via the DI module or config; use a Testcontainers DB for repository tests.

## Deploy
`./gradlew buildFatJar` (Ktor Gradle plugin) or `installDist`; container on a pinned JRE image, non-root, `MaxRAMPercentage`; `/health` endpoint; graceful shutdown (`shutdownGracePeriod`).
