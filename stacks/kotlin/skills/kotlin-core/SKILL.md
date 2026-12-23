---
name: kotlin-core
description: Use when writing Kotlin 2.4/2.5 code: null safety, data and sealed classes, context parameters, scope functions, collections, extension functions, errors and K2 compiler specifics.
---
# Kotlin core

## Versions
Kotlin 2.5.0 (2026-12-02) is current; 2.4 (2026-06-03) is supported to 2027-12-03. K2 is the only compiler frontend from 2.4 (`-language-version=1.9` is rejected). 2.4 stabilized **context parameters** and explicit backing fields and added Java 26 support and a stable UUID API; collection literals are experimental opt-in. The stdlib has an 18-month support window per release line. Check `kotlin` in `libs.versions.toml`/`build.gradle.kts` before using new features; experimental ones need `@OptIn`.

## Idioms
- `val` over `var`; immutable collections in APIs (`List`, `Map`); `data class` for values (copy, equals), `value class` for typed IDs/units (zero-cost wrappers), `enum`/`sealed interface` for closed sets with exhaustive `when`.
- **Null safety**: no `!!` in production code; use `?.`, `?:`, `let`, `requireNotNull(x) { "msg" }`, early returns. Platform types from Java: add nullability explicitly at the boundary.
- `when` as an expression without `else` over sealed types so new subtypes break the build.
- Default and named arguments instead of overload telescopes. Top-level functions and extension functions for utilities; keep extensions near their use, not in giant `Utils.kt`.
- `require`/`check`/`error` for preconditions and state. `Result<T>` or sealed result types for expected failures; exceptions for the unexpected. Do not catch `CancellationException` without rethrowing.
- Scope functions: `let` (nullable transform), `apply` (configure object), `also` (side effect), `run`/`with` sparingly; do not nest more than one level.
- Sequences (`asSequence()`) only for big pipelines with multiple intermediate ops; otherwise plain collection operators are faster and clearer.
- `lazy {}` for expensive single init; `lateinit` only for framework-injected vars; avoid `object` singletons holding mutable state.
- **Context parameters** (stable in 2.4) replace ad-hoc "receiver bundles" for implicit dependencies like loggers or transactions; use sparingly and keep them visible in signatures.
- DSLs: `@DslMarker`, lambdas with receivers; keep them small.

## Interop
- Java calling Kotlin: `@JvmStatic`, `@JvmOverloads`, `@JvmField`, `@Throws` where needed. Kotlin calling Java: respect `@Nullable`/JSpecify annotations.
- Multiplatform: `expect/actual` at the edges, shared logic in `commonMain`.

## Style and tooling
Official style (ktlint or ktfmt, detekt). Explicit API mode (`kotlin { explicitApi() }`) for libraries. Warnings as errors in CI (`allWarningsAsErrors`). Build with Gradle Kotlin DSL and a version catalog.

## Done
`./gradlew ktlintCheck detekt test` green · no `!!` or `GlobalScope` introduced · public API documented with KDoc.
