---
name: aspnet-core
description: Use when building ASP.NET Core web APIs and apps on .NET 10/11: minimal APIs, controllers, validation, ProblemDetails, auth, OpenAPI, middleware, options, health checks and Blazor basics.
---
# ASP.NET Core

## Program.cs shape
```csharp
var builder = WebApplication.CreateBuilder(args);
builder.Services.AddProblemDetails();
builder.Services.AddOpenApi();                       // built-in OpenAPI document (.NET 9+; 3.2 spec default in .NET 11)
builder.Services.AddAuthentication().AddJwtBearer();
builder.Services.AddAuthorization();
builder.Services.AddHealthChecks();
builder.Services.AddOptions<MyOptions>().BindConfiguration("My").ValidateDataAnnotations().ValidateOnStart();

var app = builder.Build();
app.UseExceptionHandler(); app.UseStatusCodePages();
app.UseAuthentication(); app.UseAuthorization();
app.MapOrders();                                     // endpoint group per feature (extension method)
app.MapHealthChecks("/healthz");
app.Run();
public partial class Program;                        // for WebApplicationFactory<Program>
```

## Endpoints
- **Minimal APIs** with `MapGroup("/orders").RequireAuthorization()`, typed results (`Results<Ok<OrderDto>, NotFound>`), `[AsParameters]`, endpoint filters for cross-cutting. **Controllers** (`[ApiController]`) when the project already uses them or you need filters/conventions; do not mix styles within a feature.
- Validation: DataAnnotations/FluentValidation; .NET 11 adds asynchronous validation. Reject bad input with 400/422 `ValidationProblem`. Bind to DTOs/records, **never to EF entities**; limit body size.
- Errors: `IExceptionHandler` + `AddProblemDetails()` produce RFC 9457 responses; never return exception details in production.
- Return correct codes: 201 + `Created(location)`, 204, 404, 409; idempotency keys on POSTs that charge or create.
- Pagination with `limit` caps; `AsNoTracking` reads; stream large payloads (`IAsyncEnumerable<T>`).

## Auth
- JWT bearer or cookie auth with an external IdP (OIDC) where possible. Authorization **policies** (`AddAuthorizationBuilder().AddPolicy(...)`) and resource-based checks (`IAuthorizationService`) for ownership: roles alone are not enough.
- Cookie apps: antiforgery on; SameSite settings; secure cookies. Never roll your own crypto or password hashing: use ASP.NET Core Identity or the IdP.
- Secrets: user-secrets in dev, environment/Key Vault/secret manager in prod; never in `appsettings.json` committed to git.

## Cross-cutting
CORS with a named policy and explicit origins; rate limiting middleware (`AddRateLimiter`); response compression and output caching (`AddOutputCache`) for safe GETs; HybridCache for shared cache; forwarded headers configured only for your known proxy; HTTPS redirection/HSTS; structured logging with `ILogger` and OpenTelemetry (`AddOpenTelemetry`) for traces/metrics.

## HttpClient
`IHttpClientFactory`/typed clients with `AddStandardResilienceHandler()` (Polly) for retries, timeouts and circuit breaker; never `new HttpClient()` per request; set timeouts.

## Blazor (if used)
Server-render by default, interactive render modes per component only where needed; keep secrets out of WebAssembly; validate on the server; use `[SupplyParameterFromForm]` and antiforgery for forms.

## Testing and run
`WebApplicationFactory<Program>` integration tests; `dotnet run`/`dotnet watch`; publish with `dotnet publish -c Release`; container via SDK (`PublishContainer`) on a non-root image. Health check endpoints for orchestrators.
