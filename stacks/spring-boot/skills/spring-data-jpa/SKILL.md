---
name: spring-data-jpa
description: Use when working with Spring Data JPA, Hibernate and Flyway/Liquibase: entities, repositories, queries, N+1, transactions, projections, pagination, locking and migrations.
---
# Spring Data JPA and persistence

## Entities
- Map tables with `@Entity`; surrogate key (`@Id @GeneratedValue(strategy = IDENTITY or SEQUENCE)`); `@Version` for optimistic locking on mutable aggregates. Do not use Lombok `@Data` on entities; implement `equals/hashCode` on the business/ID key carefully (or leave identity default) and keep `toString` free of lazy relations.
- Associations: `@ManyToOne(fetch = LAZY)` explicitly (it defaults to EAGER), collections lazy. Own side maintained via helper methods. Prefer unidirectional; avoid `CascadeType.REMOVE` on big graphs. Never expose entities in API responses.
- Enums as `@Enumerated(EnumType.STRING)`. Time as `Instant`/`OffsetDateTime`. Money as `BigDecimal(precision, scale)`.

## Repositories
```java
interface OrderRepository extends JpaRepository<Order, Long> {
    @EntityGraph(attributePaths = "lines")
    Optional<Order> findWithLinesById(Long id);

    Page<OrderSummary> findByCustomerId(Long customerId, Pageable pageable);   // interface/record projection

    @Query("select o from Order o where o.status = :s and o.createdAt < :before")
    List<Order> findStale(@Param("s") Status s, @Param("before") Instant before);
}
```
- Derived queries for simple cases, `@Query` (JPQL) for the rest, native SQL for DB-specific features. Always bind parameters; never concatenate.
- **Projections** (interfaces or records) for read models; fetch only needed columns.
- **Pagination**: `Pageable` with capped page size and a stable sort; use `Slice` when total count is unnecessary; keyset pagination for deep paging.

## N+1 and performance
- Detect: enable SQL logging in tests (`spring.jpa.show-sql` or datasource-proxy), assert query counts, or use Hibernate statistics.
- Fix: `@EntityGraph`, `join fetch` (one collection per query to avoid cartesian products), batch fetching (`hibernate.default_batch_fetch_size`), or a projection.
- `spring.jpa.open-in-view=false` (avoids lazy loading in the view layer and hidden queries).
- Bulk updates with JPQL `@Modifying` (clear the persistence context) or `JdbcClient`/jOOQ for heavy SQL. Batch inserts: `hibernate.jdbc.batch_size` (IDENTITY keys disable batching; use SEQUENCE).

## Transactions and concurrency
- Service-level `@Transactional`; read paths `readOnly = true`. Do not catch exceptions inside a transaction and continue (marks rollback-only).
- Optimistic locking (`@Version`) by default; pessimistic (`@Lock(PESSIMISTIC_WRITE)`) only for hot rows; idempotency via unique constraints.
- Do not call remote services or send emails inside a DB transaction; use `@TransactionalEventListener(phase = AFTER_COMMIT)` or an outbox table.

## Migrations
- **Flyway** or Liquibase; `spring.jpa.hibernate.ddl-auto=none` (or `validate`) outside throwaway dev. Versioned SQL `V12__add_orders_index.sql`, immutable once applied. Expand/contract for zero-downtime changes. Test migrations from an empty DB and from the previous schema in CI with a real DB (Testcontainers).

## Alternatives
Spring Data JDBC for simpler aggregate-oriented mapping; `JdbcClient` for SQL-first code; jOOQ for typed SQL. Choose per the project; do not mix mapping models casually.
