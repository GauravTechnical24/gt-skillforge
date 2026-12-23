# AGENTS.md (Rust)
Stack: Rust 1.100 · edition 2024 · cargo · clippy · tokio/axum for services
Commands: `cargo fmt --check` · `cargo clippy --all-targets -- -D warnings` · `cargo test` · `cargo audit`
Rules: no `unwrap()`/`expect()` in library or request paths; `thiserror` for libraries, `anyhow` for binaries; no `unsafe` without a `// SAFETY:` comment and a test; do not hold locks across `.await`.
Skills to use: rust-core, rust-web-async, rust-cargo-testing.
