---
name: rust-web-async
description: Use when building async Rust services: tokio runtime, axum handlers and extractors, tower middleware, sqlx, serde, tracing, cancellation, shared state and graceful shutdown.
---
# Rust async services (tokio + axum)

Check `Cargo.toml` for the framework in use (axum is the default recommendation; actix-web is also common) and follow it. Versions: take the current ones from `cargo add` / crates.io, do not guess from memory.

## Async rules
- One runtime (`#[tokio::main]`). Never block the executor: no `std::thread::sleep`, heavy CPU or blocking I/O in async fns. Use `tokio::task::spawn_blocking` (or a rayon pool) for CPU/blocking work.
- **Never hold a `std::sync::Mutex` guard across `.await`.** Use `tokio::sync::Mutex` only when you must hold across await; otherwise lock, copy out, drop.
- Cancellation: a future can be dropped at any `.await`; keep operations cancel-safe or make the critical section non-awaiting. `tokio::select!` drops the losing branches.
- Spawned tasks need an owner: keep `JoinHandle`s or use `JoinSet`/`TaskTracker`; propagate shutdown with `CancellationToken`.
- Bound everything: `mpsc::channel(n)`, semaphore for concurrency, timeouts via `tokio::time::timeout`.

## axum
```rust
#[derive(Clone)] struct AppState { db: PgPool }

async fn get_item(State(s): State<AppState>, Path(id): Path<i64>) -> Result<Json<Item>, AppError> {
    let item = sqlx::query_as!(Item, "select id, name from items where id = $1", id)
        .fetch_optional(&s.db).await?.ok_or(AppError::NotFound)?;
    Ok(Json(item))
}

let app = Router::new().route("/items/{id}", get(get_item)).with_state(state)
    .layer(TraceLayer::new_for_http()).layer(TimeoutLayer::new(Duration::from_secs(30)));
```
- Route path-parameter syntax differs between axum versions (`/:id` vs `/{id}`): check the version you have.
- Extractors parse and validate input (`Json`, `Path`, `Query`, `State`); body-consuming extractor goes last. Validate with the `validator` crate or manual checks after deserializing.
- One `AppError` enum implementing `IntoResponse`, mapping to status + JSON body; log the cause, return a safe message.
- Middleware via `tower`/`tower-http`: tracing, timeout, CORS, compression, request-id, body limit (`DefaultBodyLimit`).

## Data
- `sqlx` with compile-time-checked queries (`query!` needs `DATABASE_URL` or `cargo sqlx prepare` offline data committed) and migrations (`sqlx migrate`); pool size tuned to DB limits; transactions with `pool.begin()` and explicit commit. Or `diesel`/`sea-orm` if the project uses them.
- `serde` for JSON: `#[serde(deny_unknown_fields)]` on input types where strictness matters, `rename_all = "camelCase"` for APIs.

## Observability and shutdown
`tracing` + `tracing-subscriber` (JSON in prod), spans per request, never log secrets. Graceful shutdown: `axum::serve(listener, app).with_graceful_shutdown(shutdown_signal())` on SIGTERM/Ctrl-C; then close the pool.

## Config
Env via `config`/`figment`/`envy`; validate at startup; no secrets in the repo.
