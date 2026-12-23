# AGENTS.md (Spring Boot)
Stack: Spring Boot 4.2 · Spring Framework 7 · Jakarta EE 11 · Jackson 3 · Java 17+ (21+ or 25 recommended)
Commands: `./mvnw verify` or `./gradlew check`
Rules: constructor injection; `@ConfigurationProperties` over `@Value`; DTOs at the API boundary, never entities; transactions at the service layer; method security plus URL rules; no LTS label exists, plan upgrades every minor.
Skills to use: spring-boot-core, spring-data-jpa, spring-security, spring-testing.
