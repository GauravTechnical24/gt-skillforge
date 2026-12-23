---
name: spring-testing
description: Use when testing Spring Boot apps: slices (@WebMvcTest, @DataJpaTest), @SpringBootTest, MockMvc/RestTestClient, Testcontainers with @ServiceConnection, security tests and context caching.
---
# Spring Boot testing

## Choose the smallest slice
| Need | Use |
|---|---|
| Pure logic | plain JUnit, no Spring |
| Controller + validation + JSON | `@WebMvcTest(OrderController.class)` + `@MockitoBean` service |
| Repository + real SQL | `@DataJpaTest` with Testcontainers (not H2) |
| JSON mapping | `@JsonTest` |
| Outbound HTTP client | `@RestClientTest` / MockRestServiceServer or WireMock |
| Whole app, real HTTP | `@SpringBootTest(webEnvironment = RANDOM_PORT)` |

Mocks in Spring tests use `@MockitoBean`/`@MockitoSpyBean` (replacing the removed `@MockBean`/`@SpyBean` in Boot 4): verify against your version.

## Web slice
```java
@WebMvcTest(OrderController.class)
class OrderControllerTest {
    @Autowired MockMvc mvc;
    @MockitoBean OrderService service;

    @Test @WithMockUser
    void returns404WhenMissing() throws Exception {
        given(service.find(1L)).willReturn(Optional.empty());
        mvc.perform(get("/api/orders/1")).andExpect(status().isNotFound());
    }

    @Test @WithMockUser
    void rejectsInvalidBody() throws Exception {
        mvc.perform(post("/api/orders").contentType(JSON).content("{}").with(csrf()))
           .andExpect(status().isBadRequest()).andExpect(jsonPath("$.title").exists());
    }
}
```
Assert the **error shape** (ProblemDetail), validation messages and security outcomes, not only 200.

## Database tests with Testcontainers
```java
@DataJpaTest
@AutoConfigureTestDatabase(replace = NONE)
@Testcontainers
class OrderRepositoryTest {
    @Container @ServiceConnection
    static PostgreSQLContainer<?> pg = new PostgreSQLContainer<>("postgres:18");
}
```
Run Flyway/Liquibase migrations in these tests so schema and mapping are verified together. Reuse one container per suite (singleton/`@ImportTestcontainers`).

## Full-app tests
`@SpringBootTest(webEnvironment = RANDOM_PORT)` with `RestTestClient`/`WebTestClient`/`TestRestTemplate`. Few and meaningful: happy path per feature, auth flow, migration + startup. Use `@ActiveProfiles("test")` and `@DynamicPropertySource` only when `@ServiceConnection` is not enough.

## Speed and stability
- Spring caches application contexts by configuration: avoid `@DirtiesContext`, differing `@MockitoBean` sets and `@TestPropertySource` variations that fragment the cache.
- Do not `Thread.sleep`; use Awaitility. Fix clocks with a `Clock` bean.
- Keep slices thin; if you need five mocks, the class does too much.
- `@Sql`/`@Transactional` rollback for isolation; truncate in `@BeforeEach` when async work escapes the transaction.

## CI
Unit tests with Surefire, `*IT` with Failsafe; JaCoCo; run with the same JDK as production. Narrow first: `./mvnw -q -Dtest=OrderControllerTest test`.
