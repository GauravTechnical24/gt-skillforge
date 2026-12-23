---
name: rust-core
description: Use when writing or reviewing Rust 1.100 (edition 2024): ownership, lifetimes, error handling, traits, generics, iterators, modules, the never type and unsafe boundaries.
---
# Rust core

## Versions
Rust 1.100.0 (2026-11-12) is current; six-week cadence (1.101 around 2026-12-24). Edition 2024 is the newest edition. 1.100 stabilized the never type `!` (and flipped never-type fallback from `()` to `!` in older editions), the core of the custom allocator API, and Cargo dependency cooldowns. Only the latest stable gets security fixes: keep `rust-toolchain.toml` current. Set `rust-version` (MSRV) in Cargo.toml.

## Ownership and borrowing
- Prefer borrowing (`&T`, `&mut T`) over cloning; clone deliberately and only to end a borrow fight after thinking about structure. Take `&str`/`&[T]`/`impl AsRef<Path>` in parameters, return owned types.
- Fix borrow errors by shortening scopes, splitting structs, using indices or IDs, or restructuring ownership, not by sprinkling `Rc<RefCell<_>>`/`Arc<Mutex<_>>`.
- Lifetimes: elide when possible; name them only when the compiler needs it; a struct holding references needs a lifetime, consider owning the data instead.

## Errors
- No `unwrap()`/`expect()`/indexing panics on request, I/O or user-input paths. `expect("invariant: ...")` only for genuine invariants.
- Libraries: a typed error enum with `thiserror`. Binaries/apps: `anyhow::Result` with `.context("...")`. Use `?` everywhere; implement `From` for conversions.
- Return `Result<T, E>`/`Option<T>`; do not use sentinel values.

## Types and traits
- Model with enums and `match` (exhaustive; avoid `_ =>` when new variants should force review). Newtypes for IDs and units. Builders for many optional fields. `#[non_exhaustive]` on public enums/structs that may grow.
- Traits: small, with defaults; generics (`impl Trait`, `T: Bound`) for static dispatch, `dyn Trait` for heterogeneous collections or plugin boundaries. Derive `Debug, Clone, PartialEq, Eq, Hash, Default` where meaningful; implement `Display` for user-facing text.
- Iterators over index loops: `iter().map().filter().collect()`, `windows`, `chunks`, `zip`, `fold`; `collect::<Result<Vec<_>,_>>()` to short-circuit errors. Avoid needless intermediate `Vec`s.
- Strings: `String` owned, `&str` borrowed; bytes vs chars vs graphemes differ; do not slice `str` at arbitrary byte indices.

## Modules and API
`lib.rs` exports a small public API; everything else `pub(crate)`. Document public items with `///` and runnable examples (doctests). Semver: removing/changing public items is breaking; check with `cargo semver-checks` for libraries.

## Unsafe
Avoid. If needed: smallest possible block, a `// SAFETY:` comment stating the invariant, a safe wrapper, tests (and Miri: `cargo +nightly miri test`). `#![forbid(unsafe_code)]` in crates that need none.

## Before done
`cargo fmt --check` · `cargo clippy --all-targets --all-features -- -D warnings` · `cargo test --all-features` · `cargo doc --no-deps` · `cargo audit`/`cargo deny check`.
