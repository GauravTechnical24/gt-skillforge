---
name: swift-concurrency
description: Use for Swift 6 concurrency: async/await, actors, @MainActor, Sendable, structured concurrency, strict-concurrency migration, data-race errors.
---

# Swift 6 concurrency

- UI-facing types and view models: `@MainActor`. Shared mutable state: `actor` or immutable value types. Types crossing isolation boundaries: `Sendable` (prefer structs/enums; `@unchecked Sendable` needs a written reason).
- Prefer structured concurrency (`async let`, `TaskGroup`) over unstructured `Task {}`; avoid `Task.detached` unless isolation must be dropped deliberately. Honor cancellation (`try Task.checkCancellation()`), tie tasks to view lifetime with `.task`.
- Bridge callbacks with `withCheckedThrowingContinuation` (resume exactly once); streams with `AsyncStream`.
- Migration: enable strict concurrency in Swift 5 mode, fix warnings module by module, then switch to Swift 6 language mode. Do not silence errors with `nonisolated(unsafe)` or `@preconcurrency` without a note.
- Never block the main actor with synchronous I/O or `Thread.sleep`; never use semaphores to wait on async work.
- Errors: typed domain errors mapped at the boundary; `throws` over optionals for failure with reasons.
- Tests: `async` tests with Swift Testing; inject clocks/schedulers instead of sleeping.
