---
name: java-core
description: Use when writing or reviewing modern Java 21/25/27: records, sealed types, pattern matching, virtual threads, structured concurrency status, streams, collections, errors and immutability.
---
# Java core

## Versions
Java 25 is the current LTS (Sept 2025); Java 27 (2026-09-15) is the latest feature release and a non-LTS; Java 26 is also out. Use LTS (21 or 25) for production unless the team upgrades every six months. Preview/incubator features need `--enable-preview` and are not stable: do not use them in production code. Check `java -version` and the build's `release`/toolchain before using newer syntax.

## Modern language use
- **Records** for immutable data carriers (`record Money(BigDecimal amount, Currency cur) {}`), with compact constructors for validation. **Sealed interfaces + records** model closed alternatives; **switch expressions with pattern matching** make them exhaustive (no `default` so new variants break the build).
- `var` for obvious local types only. Text blocks for multi-line strings. `instanceof` patterns instead of casts.
- **Immutability by default**: `final` fields, `List.of`/`Map.of`/`Set.of`, `Collections.unmodifiable*`, copy on the way in (`List.copyOf`). Avoid setters.
- `Optional` only as a return type; never as a field, parameter or collection element; do not call `get()` without `isPresent` — use `orElseThrow`, `map`, `orElse`.
- Equality: if you override `equals` also `hashCode`; records give both. Use `Objects.requireNonNull` with a message at API boundaries.
- Money: `BigDecimal` with explicit scale/rounding, never `double`. Time: `java.time` (`Instant` for timestamps, `ZonedDateTime` only when zones matter), never `Date`/`Calendar`.
- Strings: `String.format`/`formatted`, `StringBuilder` in loops, `String.join`; compare with `equals`.

## Errors
- Checked exceptions for recoverable conditions callers must handle; unchecked for programming errors. Never `catch (Exception e)` and ignore; never `catch Throwable`. Use try-with-resources for every `AutoCloseable`. Preserve causes (`new X("msg", cause)`). Do not use exceptions for control flow.

## Concurrency
- **Virtual threads** (final since 21): `Executors.newVirtualThreadPerTaskExecutor()` for blocking I/O workloads; one task per thread, do not pool them, do not use them for CPU-bound work. Avoid long blocking inside `synchronized` (pinning; improved in later releases, still prefer `ReentrantLock`). Limit concurrency with a `Semaphore`.
- Prefer `java.util.concurrent` (`ExecutorService`, `CompletableFuture`, `ConcurrentHashMap`, `AtomicX`, `LongAdder`) over raw threads/wait-notify. Structured concurrency and scoped values have been in preview across several releases: confirm their status in the JDK you target before use.
- Shared mutable state needs a documented owner and lock; prefer immutable messages.

## Collections and streams
- Right collection: `ArrayList` default, `ArrayDeque` for stacks/queues, `HashMap`/`LinkedHashMap`/`TreeMap` by ordering need, `EnumMap`/`EnumSet` for enums. Sequenced collections (`getFirst`, `reversed`) since 21.
- Streams for transformations, plain loops for side effects and complex control flow. No stateful lambdas; avoid parallel streams unless measured.

## Style and tooling
Formatter and static analysis in the build (Spotless/Checkstyle, SpotBugs/Error Prone, PMD); `-Xlint:all -Werror` where feasible; null annotations (JSpecify) at API boundaries. Names: classes `PascalCase`, methods/fields `camelCase`, constants `UPPER_SNAKE`; packages lower-case reverse-domain.

## Done
Compiles on the project's JDK with warnings clean · tests pass · no new preview features · public API documented with Javadoc.
