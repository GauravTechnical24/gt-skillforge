---
name: go-web-api
description: Use when building Go HTTP services: net/http ServeMux routing, handlers, middleware, JSON, validation, slog, graceful shutdown, database/sql, config and project structure.
---
# Go web APIs (stdlib first)

## Server
```go
mux := http.NewServeMux()
mux.HandleFunc("GET /items/{id}", h.getItem)      // Go 1.22+ method + path patterns
mux.HandleFunc("POST /items", h.createItem)

srv := &http.Server{
    Addr: ":8080", Handler: chain(mux, recoverMW, logMW, authMW),
    ReadHeaderTimeout: 5 * time.Second, ReadTimeout: 15 * time.Second,
    WriteTimeout: 30 * time.Second, IdleTimeout: 60 * time.Second,
}
```
`r.PathValue("id")` reads path params. Set **all** timeouts; the zero-value server has none. A router library (chi, echo, gin) is optional; the stdlib covers most needs.

## Handlers
- Handler = thin: decode -> validate -> call service -> encode. Business logic in a service type with an interface at the consumer.
- Limit bodies: `r.Body = http.MaxBytesReader(w, r.Body, 1<<20)`; `json.NewDecoder(r.Body)` with `DisallowUnknownFields()`; check decode errors -> 400.
- Respond through one helper that sets `Content-Type`, status and writes JSON; errors in one shape: `{"error":{"code":"not_found","message":"..."}}`. Map domain errors to status codes in one place; never leak internal errors.
- Use `r.Context()` for downstream calls. Return after writing an error.
- Status codes: 201 + `Location`, 204, 400, 401, 403, 404, 409, 422, 429, 500.
- Go 1.27 adds `encoding/json/v2`; use it only if the project already adopted it.

## Middleware
`func(http.Handler) http.Handler`: request id, structured logging, panic recovery, auth, CORS, timeout (`http.TimeoutHandler`), rate limit. Order: recover -> request id -> log -> auth -> handler.

## Logging and config
- `log/slog` with a JSON handler; pass loggers explicitly or via context; fields not string concatenation; never log secrets or full bodies.
- Config from env (parse once at startup, validate, fail fast); no globals. Secrets from env/secret manager.

## Database
- `database/sql` with `pgx` (Postgres) or the driver you use; `db.SetMaxOpenConns/SetMaxIdleConns/SetConnMaxLifetime`; always `QueryContext`/`ExecContext`; `defer rows.Close()` and check `rows.Err()`; parameterized queries only; transactions via a helper that rolls back on error/panic.
- `sqlc` or hand-written SQL beats a heavy ORM for most services; migrations with `goose`/`golang-migrate`/Atlas, committed and reviewed.

## Graceful shutdown
```go
ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
defer stop()
go func(){ _ = srv.ListenAndServe() }()
<-ctx.Done()
shutdownCtx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
defer cancel()
_ = srv.Shutdown(shutdownCtx)
```
Also close DB pools and flush logs. Expose `/healthz` and `/readyz`.

## Security
Validate input; authenticate then authorize per resource; TLS at the proxy; CORS explicit; `govulncheck` in CI; no `http.DefaultClient` for outbound calls (set timeouts); `gosec`/`staticcheck`.
