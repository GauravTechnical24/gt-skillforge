---
name: java-testing
description: Use when writing Java tests: JUnit 5, AssertJ, Mockito, parameterized tests, Testcontainers, test slices, time control, flaky-test handling and coverage with JaCoCo.
---
# Java testing

## Stack
JUnit 5 (Jupiter) + AssertJ for assertions + Mockito for mocks; Testcontainers for real databases/brokers; JaCoCo for coverage. Use the framework's test starter if one exists (Spring: `spring-boot-starter-test`).

## Unit tests
```java
class PriceCalculatorTest {
    @Test
    void appliesDiscountToTotal() {
        var calc = new PriceCalculator(new FixedClock(...));
        assertThat(calc.total(items, Discount.TEN_PERCENT)).isEqualByComparingTo("90.00");
    }

    @ParameterizedTest @CsvSource({"0,0", "1,1", "-1,0"})
    void clampsNegative(int in, int out) { assertThat(clamp(in)).isEqualTo(out); }

    @Test
    void rejectsNullItems() {
        assertThatThrownBy(() -> calc.total(null, d)).isInstanceOf(NullPointerException.class).hasMessageContaining("items");
    }
}
```
- Name by behavior (`appliesDiscountToTotal`), `@DisplayName` optional. One behavior per test. Given/When/Then.
- AssertJ: `assertThat(list).containsExactly(...)`, `extracting`, `usingRecursiveComparison()` for objects, `assertThatThrownBy`.
- `@ParameterizedTest` with `@CsvSource`, `@MethodSource`, `@EnumSource` instead of loops. `@Nested` classes to group states. `@TempDir` for files.

## Mocking
- Mock collaborators at boundaries (HTTP clients, repositories in unit tests), not value objects or the class under test. Prefer fakes for simple dependencies.
- Mockito: `@ExtendWith(MockitoExtension.class)`, `when(...).thenReturn(...)`, `verify(...)` only for meaningful interactions, `ArgumentCaptor` to inspect arguments. Strict stubs on (unused stubs fail). Do not mock static/final unless unavoidable (`mockito-inline` is default in recent versions).
- Time and randomness: inject `Clock`/`Random`; never `Thread.sleep` in tests (use Awaitility for async: `await().atMost(2, SECONDS).untilAsserted(...)`).

## Integration tests
- **Testcontainers** with the production DB engine (`PostgreSQLContainer`), static shared container per class/suite for speed, `@ServiceConnection` (Spring Boot 3.1+) to wire it. Never use H2 as a stand-in for Postgres/MySQL semantics.
- Separate unit (`*Test`, Surefire) and integration (`*IT`, Failsafe) executions so the fast loop stays fast.
- Reset state per test (transaction rollback or truncation); tests must not depend on order.

## Coverage and quality
JaCoCo report in CI with a sensible floor on changed code; mutation testing (PIT) on critical logic. Coverage is a floor, not the goal.

## Rules
Bug fix = failing test first · no network, real clock or shared static state in unit tests · tests are deterministic and parallel-safe · never disable a failing test without an issue link and a reason.
Run narrow first: `./mvnw -q -Dtest=PriceCalculatorTest test` or `./gradlew test --tests '*PriceCalculatorTest'`.
