# AGENTS.md (Java)
Stack: Java 25 LTS (27 current) · Maven or Gradle · JUnit 5
Commands: `./mvnw verify` or `./gradlew check`
Rules: records and sealed types for data; `Optional` only for return values; try-with-resources; no catching `Exception` blindly; virtual threads for blocking I/O (Java 21+) and no pinning in `synchronized` blocks around I/O; immutable by default.
Skills to use: java-core, java-testing, java-build.
