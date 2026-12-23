---
name: dotnet-testing
description: Use when testing .NET code: xUnit v3, NUnit or MSTest, FluentAssertions alternatives, NSubstitute/Moq, WebApplicationFactory, Testcontainers, snapshot tests and coverage.
---
# .NET testing

Use the project's framework (xUnit is the default in templates; NUnit and MSTest are also supported). Check `Microsoft.NET.Test.Sdk` and the test runner packages. Microsoft Testing Platform is the newer runner: follow the repo's `global.json`/`dotnet test` setup.

## Unit tests
```csharp
public class PriceCalculatorTests
{
    [Theory]
    [InlineData(100, 10, 90)]
    [InlineData(0, 10, 0)]
    public void Applies_discount(decimal total, decimal pct, decimal expected)
        => Assert.Equal(expected, new PriceCalculator().Apply(total, pct));

    [Fact]
    public void Throws_on_negative_total()
        => Assert.Throws<ArgumentOutOfRangeException>(() => new PriceCalculator().Apply(-1, 10));
}
```
- Name `Method_Condition_Result` or a plain sentence; one behavior per test; Arrange/Act/Assert.
- Assertions: built-in `Assert`, or a maintained assertion library the repo already uses (check the license of FluentAssertions before adding it; Shouldly is an alternative).
- Mocks: NSubstitute or Moq at boundaries (HTTP, clock, repositories). Prefer fakes. Use `FakeTimeProvider` (`Microsoft.Extensions.TimeProvider.Testing`) instead of `DateTime.Now`.
- `async Task` tests; never `async void`; `await Assert.ThrowsAsync<...>`. Use a `CancellationToken` with timeout for tests that could hang.

## Integration tests
```csharp
public class OrdersApiTests(WebApplicationFactory<Program> factory) : IClassFixture<WebApplicationFactory<Program>>
{
    [Fact]
    public async Task Get_unknown_order_returns_404()
    {
        var client = factory.WithWebHostBuilder(b => b.ConfigureTestServices(s => { /* swap auth/db */ })).CreateClient();
        var res = await client.GetAsync("/orders/999");
        Assert.Equal(HttpStatusCode.NotFound, res.StatusCode);
    }
}
```
- Add `public partial class Program;` so `WebApplicationFactory<Program>` works with top-level statements.
- Real databases with **Testcontainers** (`Testcontainers.PostgreSql`): one container per collection/fixture, apply migrations, reset with Respawn or transactions. Do not use the EF in-memory provider for behavior that depends on SQL semantics.
- Replace auth with a test scheme (fake claims) so endpoints are tested with authorization on; assert 401/403 paths.

## Other tools
Snapshot/approval tests (Verify) for serialized outputs; Bogus/AutoFixture for data; BenchmarkDotNet for performance (separate project, not in the test run); `coverlet`/`dotnet-coverage` for coverage; mutation testing with Stryker.NET on core logic.

## Rules
Deterministic tests (no real clock, network, random, shared static state) · tests parallel-safe (xUnit runs classes in parallel: use collections for shared fixtures) · bug fix = failing test first · never `Thread.Sleep`.
Run narrow: `dotnet test --filter "FullyQualifiedName~PriceCalculatorTests"`, then the solution. CI: `dotnet test --no-build --collect:"XPlat Code Coverage"`.
