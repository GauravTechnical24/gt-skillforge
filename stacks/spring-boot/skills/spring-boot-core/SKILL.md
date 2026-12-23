---
name: spring-boot-core
description: Use when building Spring Boot 4.x apps: project structure, auto-configuration, configuration properties, REST controllers, validation, error handling, profiles, actuator, observability.
---
# Spring Boot core

## Versions
Spring Boot 4.2.0 (2026-11-19) is current; 4.1 (2026-06-10) and 4.0 (2025-11-20) are still in OSS support; 3.5 OSS support ended 2026-06-30. Boot 4 = Spring Framework 7, Jakarta EE 11 (Servlet 6.1+), Jackson 3 by default, JSpecify null-safety, modular auto-configuration, built-in API versioning and resilience features (retry/concurrency limits). Baseline Java 17; 21+ recommended; Java 25 supported; up to 26/27 per the release's system requirements. No LTS label: plan to move up a minor about every six months. Read the "Spring Boot 4.x Release Notes" wiki before upgrading and use OpenRewrite recipes for migrations.

## Structure
```
com.example.app/
  Application.java          # @SpringBootApplication
  orders/                   # package by feature
    OrderController.java  OrderService.java  OrderRepository.java  Order.java  dto/
  config/  common/
```
Package by feature, not by layer type.

## Rules
- **Constructor injection** only (single constructor, no `@Autowired` needed); fields `final`.
- Config: `@ConfigurationProperties("app.x")` on a record with `@Validated`, not scattered `@Value`. Profiles per environment; secrets from env/secret manager, never in `application.yml` in git.
- Controllers: thin; map DTO <-> domain in the service or a mapper; **never expose JPA entities** over the API. `@Valid @RequestBody` with Bean Validation annotations on DTO records. Return `ResponseEntity` or the body with `@ResponseStatus`.
- One global `@RestControllerAdvice` returning RFC 9457 `ProblemDetail`; map domain exceptions to statuses; never leak stack traces.
- `@Transactional` on service methods (not controllers/repositories), `readOnly = true` for queries; self-invocation bypasses proxies; keep transactions short, no remote calls inside.
- Use `RestClient` (sync) or `WebClient` (reactive) for outbound HTTP with timeouts; declarative `@HttpExchange` interfaces for clients.
- Choose MVC (+ virtual threads: `spring.threads.virtual.enabled=true`) or WebFlux, not both in one app.
- Avoid `@Component` scanning surprises: keep `@SpringBootApplication` at the root package.

## Actuator and observability
`spring-boot-starter-actuator`: expose only `health`, `info`, `metrics`, `prometheus` over a **separate management port** or behind auth; liveness/readiness probes for Kubernetes; Micrometer metrics + tracing (OpenTelemetry); structured logging (`logging.structured.format.console=ecs`/`logstash`) without PII.

## Build and run
`./mvnw spring-boot:run`, `./gradlew bootRun`; image: `bootBuildImage`/`spring-boot:build-image`. DevTools and Docker Compose support for local dev only (`developmentOnly`).

## Done
Starts with the prod profile and a clean config · validation and error shape tested · `./mvnw verify` green · no entity leaks in DTOs · actuator locked down.
