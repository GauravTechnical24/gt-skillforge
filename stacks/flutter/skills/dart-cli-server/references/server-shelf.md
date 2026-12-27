# Dart HTTP servers with shelf (and alternatives)

Read when: building or deploying a Dart backend or BFF: routing, middleware, auth, DB access, observability, Docker, scaling, or choosing between shelf, Dart Frog and Serverpod.
Targets: Dart 3.14, `shelf`, `shelf_router`, `shelf_static`, the postgres package, `drift`, `logging`; Dart Frog and Serverpod (verify maintenance and versions on pub.dev). Source: dart.dev/tutorials/server/httpserver, pub.dev/packages/shelf.

## Structure

```
bin/server.dart            # config, wiring, bind, signals
lib/src/{app.dart (Router + pipeline), routes/, middleware/, services/, repositories/, models/}
test/
Dockerfile  pubspec.yaml
```

## Skeleton

```dart
Future<void> main() async {
  final cfg = Config.fromEnv(Platform.environment);          // PORT, DATABASE_URL, JWT_SECRET...: fail fast if missing
  final db = await Database.connect(cfg.databaseUrl);
  final app = buildApp(db, cfg);                             // returns a Handler
  final server = await shelf_io.serve(app, InternetAddress.anyIPv4, cfg.port, shared: true);
  Logger('server').info('listening on :${server.port}');
  ProcessSignal.sigterm.watch().listen((_) async { await server.close(force: false); await db.close(); exit(0); });
}

Handler buildApp(Database db, Config cfg) {
  final router = Router()
    ..get('/healthz', (_) => Response.ok('ok'))
    ..mount('/v1/todos/', TodoApi(TodoRepo(db)).router.call);
  return const Pipeline()
      .addMiddleware(requestId())
      .addMiddleware(logRequests(logger: structuredLogger))
      .addMiddleware(errorMapper())                           // domain errors → status + JSON problem
      .addMiddleware(corsAllowlist(cfg.allowedOrigins))
      .addMiddleware(bodyLimit(1 << 20))
      .addHandler(router.call);
}
```
Handlers are plain functions: `Future<Response> list(Request r) async { ... return Response.ok(jsonEncode(data), headers: {'content-type': 'application/json'}); }`. Path params: `router.get('/<id|[0-9]+>', (Request r, String id) => ...)`.

## Middleware you need

| Concern | Implementation |
|---|---|
| Request id / trace | read `x-request-id` or `traceparent`, else generate; add to response and logs |
| Errors | catch typed exceptions: `NotFound`→404, `Validation`→422 with field errors, `Unauthorized`→401, unexpected→500 generic body + log with stack |
| Auth | `Authorization: Bearer` → verify JWT (`dart_jsonwebtoken`, verify) with key rotation (JWKS), put `Principal` in `request.context`; authorize per route/resource in handlers (object-level) |
| Validation | parse body into typed DTO; reject unknown/oversize; never trust client ids |
| CORS | explicit origin allowlist; handle `OPTIONS` |
| Rate limiting | per IP/user (in-memory token bucket for single node; Redis for many) |
| Compression | usually at the reverse proxy |
| Timeouts | `.timeout()` on DB/HTTP calls; server idle timeout via `HttpServer.idleTimeout` |

## Data access

| Option | Use |
|---|---|
| the pub.dev postgres package (v3) + SQL | direct, pooled (`Pool.withEndpoints`, verify API) |
| Drift on server | typed queries, migrations, also works with sqlite |
| Serverpod ORM | when using Serverpod |
Rules: parameterised queries only; transactions around multi-step writes; migrations versioned in repo (`sql/001_init.sql` applied by a tool; Serverpod/Drift have built-in); connection pool sized to instances × cores; DTO ↔ row mapping in repositories.

## Observability

JSON logs (`{"ts","level","msg","requestId","route","status","ms"}`) to stdout; metrics endpoint (Prometheus text) or OpenTelemetry (`opentelemetry` Dart package, verify maturity); `/healthz` (liveness) and `/readyz` (DB reachable). Errors to Sentry (`sentry` Dart package).

## Docker (multi-stage, official pattern)

```dockerfile
FROM dart:stable AS build
WORKDIR /app
COPY pubspec.* ./
RUN dart pub get
COPY . .
RUN dart pub get --offline && dart compile exe bin/server.dart -o bin/server

FROM scratch
COPY --from=build /runtime/ /
COPY --from=build /app/bin/server /app/bin/
EXPOSE 8080
ENV PORT=8080
CMD ["/app/bin/server"]
```
`scratch` has no CA bundle beyond `/runtime`'s (included by the Dart image); if you need shell/curl use `debian:stable-slim` + `ca-certificates`. Run as non-root (`USER`), set resource limits, read-only FS, secrets via env/secret manager. Deploy targets: Cloud Run (stateless, scale to zero; `shared: true` and PORT env), Fly.io, Kubernetes, VPS + systemd behind Caddy/nginx. Pin `dart:<version>` in production.

## Concurrency and scaling

One isolate handles requests asynchronously; CPU-heavy work (image processing, large JSON) → `Isolate.run`. Scale vertically with `shared: true` and multiple isolates each calling `serve` (use `Isolate.spawn` with N workers), then horizontally behind a load balancer. Keep the service stateless (sessions in DB/Redis). WebSockets: `shelf_web_socket`; track connections for graceful shutdown.

## Alternatives

| Framework | Strength | Watch |
|---|---|---|
| Dart Frog | file-based routing, middleware, hot reload, easy deploy | verify release cadence; built on shelf |
| Serverpod | generated typed client for Flutter, ORM, migrations, auth, caching, streaming, scheduled tasks | its own conventions and deployment (Serverpod Cloud/Docker); upgrade with Flutter versions |
| Plain shelf | minimum dependencies, full control | you assemble everything |

## Testing

```dart
test('GET /v1/todos returns list', () async {
  final app = buildApp(FakeDb(), testConfig);
  final res = await app(Request('GET', Uri.parse('http://localhost/v1/todos/'), headers: {'authorization': 'Bearer $token'}));
  expect(res.statusCode, 200);
  expect(jsonDecode(await res.readAsString()), isA<List>());
});
```
Integration: spin Postgres via Testcontainers/Docker compose in CI; contract tests against the OpenAPI spec (generate spec with a doc tool or maintain by hand); load-test with `k6`/`wrk` before launch.

## Security

HTTPS terminated at proxy, HSTS; secure headers middleware; input size limits; object-level authorization on every resource; secrets from env (never in repo/image); dependency audit (`dart pub outdated`, osv-scanner); no stack traces to clients; log redaction; CSRF only if cookie sessions.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Server dies on a bad request | unhandled async error | `errorMapper` + `runZonedGuarded` around `serve` |
| `Connection closed before full header` | proxy/idle timeouts | align keep-alive/idle timeouts |
| Cloud Run 503 on start | not listening on `$PORT`/`0.0.0.0` | bind `anyIPv4`, read PORT |
| Slow under load | sync/CPU work on main isolate; pool too small | isolates, tune pool |
| JSON dates mismatch client | local time serialised | always UTC ISO-8601 |
| CORS fails only for PUT/DELETE | preflight not handled | OPTIONS handler |

## Checklist

- [ ] Config from env with fail-fast validation
- [ ] Error mapping, auth, validation, request ids, JSON logs in the pipeline
- [ ] Health/readiness endpoints, graceful SIGTERM shutdown
- [ ] Multi-stage Docker image, non-root, pinned SDK
