---
name: rust-cargo-testing
description: Use when managing Cargo workspaces, features, dependencies, tests, benchmarks, clippy/rustfmt config, supply-chain checks, MSRV and release builds in Rust projects.
---
# Cargo, testing and quality

## Workspace and manifest
```toml
[workspace]
members = ["crates/*"]
resolver = "3"                      # edition 2024 default

[workspace.package]
edition = "2024"
rust-version = "1.90"               # set to your real MSRV

[workspace.dependencies]
serde = { version = "1", features = ["derive"] }

[workspace.lints.clippy]
all = { level = "warn", priority = -1 }
```
Members inherit with `serde.workspace = true` and `[lints] workspace = true`. Commit `Cargo.lock` for binaries (and for libraries if CI needs reproducibility). Cargo is rust-version aware: the resolver prefers dependency versions compatible with your MSRV.

## Features
Additive only (enabling a feature must never remove API). Default features small. Test `--no-default-features` and `--all-features` (and key combos with `cargo hack --feature-powerset` for libraries).

## Dependencies
- `cargo add name` (do not hand-type versions from memory), `cargo update -p name`, `cargo tree -d` to find duplicates, `cargo udeps`/`cargo machete` for unused.
- Cargo supports opt-in dependency cooldowns (1.100): wait a few days before adopting brand-new releases to reduce supply-chain risk, if your policy wants it.
- Supply chain: `cargo audit` and `cargo deny check` (advisories, licenses, bans, sources) in CI; vet new crates (maintainers, downloads, unsafe usage); prefer fewer dependencies.

## Tests
- Unit tests in `#[cfg(test)] mod tests` beside code; integration tests in `tests/`; doctests in `///` examples (they compile and run).
- Run: `cargo test`, `cargo test name -- --nocapture`, `cargo nextest run` (faster, if installed). Use `#[should_panic]` sparingly; prefer `Result`-returning tests and `assert!(matches!(..))`.
- Table/property tests: `rstest`, `proptest`/`quickcheck`. Snapshot tests: `insta` (review diffs, do not blindly accept).
- Async tests: `#[tokio::test]`. Mock with traits and fakes; `mockall` only when needed. Isolate I/O with `tempfile`.
- Coverage: `cargo llvm-cov`. Do not chase a number.
- Benchmarks: `criterion` or `divan`; run in release; compare against a baseline.

## Quality gate (CI)
```
cargo fmt --all --check
cargo clippy --workspace --all-targets --all-features -- -D warnings
cargo test --workspace --all-features
cargo doc --workspace --no-deps          # RUSTDOCFLAGS="-D warnings"
cargo deny check && cargo audit
```
Pin the toolchain with `rust-toolchain.toml` (channel + components `rustfmt`, `clippy`).

## Release
`[profile.release]`: `lto = "thin"`, `codegen-units = 1`, `strip = true`, `panic = "abort"` only if acceptable. Cross-compile with `cross` or `cargo zigbuild`; build in CI, not on laptops. Publish crates with `cargo publish --dry-run` first; ask before the real publish.
