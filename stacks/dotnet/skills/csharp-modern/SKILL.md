---
name: csharp-modern
description: Use when writing or reviewing C# 14/15 on .NET 10 LTS or .NET 11: nullable types, records, pattern matching, union types, async/await, LINQ, DI, collections and performance.
---
# C# and .NET core

## Versions
.NET 11 (2026-11-10) is a Standard Term Support release with C# 15 (supported 2 years, to 2028-11-14). .NET 10 is LTS (also to 2028-11-14) with C# 14. .NET 8 and 9 reached end of support on 2026-11-10: migrate them. C# 15 adds union types (`union` keyword, exhaustive `switch`), closed hierarchies, collection-expression arguments, extension indexers and labeled `break`/`continue`. Target the project's `TargetFramework`/`LangVersion`; do not use C# 15 syntax in a net10.0 project unless `LangVersion` is raised deliberately. Check `dotnet --version`, `global.json`.

## Defaults
- `<Nullable>enable</Nullable>`, `<ImplicitUsings>enable</ImplicitUsings>`, `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>` (at least for nullable warnings), analyzers on (`AnalysisMode`, `EnforceCodeStyleInBuild`). Central package management (`Directory.Packages.props`) and `Directory.Build.props` for shared settings.
- File-scoped namespaces, primary constructors, `record`/`record struct` for immutable data, `required` and `init` members, collection expressions `[1, 2, ..rest]`, `is`/switch pattern matching, `string` interpolation, raw string literals.
- Nullable reference types are a contract: never `!` (null-forgiving) to silence warnings without a comment; validate at boundaries (`ArgumentNullException.ThrowIfNull`).
- Prefer `IReadOnlyList<T>`/`IEnumerable<T>` parameters, concrete returns; immutable models; `enum` + `switch` expression or sealed hierarchies/unions for closed sets (no catch-all discard if the compiler can prove exhaustiveness).

## Async
- Async all the way: `async Task`/`ValueTask`, never `.Result`, `.Wait()`, `GetAwaiter().GetResult()` in request paths. Suffix `Async`. Accept and forward a `CancellationToken` through every layer.
- `async void` only for event handlers. `ConfigureAwait(false)` in libraries, not in ASP.NET Core app code.
- `Task.WhenAll` for independent work; bound parallelism (`Parallel.ForEachAsync` with `MaxDegreeOfParallelism`, `SemaphoreSlim`); `await using` for `IAsyncDisposable`; `Channel<T>` for producer/consumer.
- Do not fire-and-forget unobserved tasks; use a hosted `BackgroundService` and a queue.

## LINQ and collections
LINQ for clear transformations; materialize once (`ToList`) when enumerating multiple times; avoid LINQ in hot loops (`foreach`, `Span<T>`); `Dictionary`/`HashSet` for lookups; `FrozenDictionary`/`FrozenSet` for read-only lookup tables; `ImmutableArray` for immutable.

## Errors
Exceptions for exceptional cases, `Result`-style returns or `TryX` patterns for expected failures; never `catch (Exception)` without logging/rethrow (`throw;`, not `throw ex;`); custom exceptions derive from `Exception` with context; `using` declarations for disposables.

## Dependency injection
Constructor injection; register with the right lifetime (singleton must not capture scoped services); no service locator (`IServiceProvider` in business code); `IOptions<T>`/`IOptionsMonitor<T>` with validation (`ValidateOnStart`) for config; `TimeProvider` instead of `DateTime.Now` for testability; `ILogger<T>` with message templates (`LoggerMessage` source generator for hot paths), no string interpolation in log calls.

## Performance
Measure with BenchmarkDotNet and `dotnet-counters`/`dotnet-trace`; reduce allocations (`Span<T>`, `ArrayPool`, `StringBuilder`, avoid boxing); `static` lambdas; `sealed` classes; `System.Text.Json` source generation for hot serializers. JIT/Native AOT: only for APIs that are trim/AOT-safe (no unrestricted reflection).

## Done
`dotnet format --verify-no-changes` · `dotnet build -warnaserror` · `dotnet test` · no new nullable suppressions · public API XML-documented.
