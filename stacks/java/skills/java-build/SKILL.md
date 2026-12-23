---
name: java-build
description: Use when configuring Java builds: Maven or Gradle, toolchains, dependency management/BOMs, multi-module layout, reproducible builds, CI, native images and container images.
---
# Java build and packaging

Follow the project's tool (`pom.xml` = Maven, `build.gradle(.kts)` = Gradle). Use the wrapper (`./mvnw`, `./gradlew`) and commit it; never rely on a globally installed version.

## Maven
- `<maven.compiler.release>25</maven.compiler.release>` (use `release`, not `source/target`). Manage versions in `<dependencyManagement>` or import a BOM (`spring-boot-dependencies`, `junit-bom`); no versions repeated in modules.
- Plugins pinned with versions: `maven-compiler`, `surefire` (unit), `failsafe` (integration), `jacoco`, `spotless`/`checkstyle`, `enforcer` (require Java/Maven versions, ban duplicate classes, `dependencyConvergence`).
- Multi-module: parent POM with `<modules>`, shared properties; build one module + deps: `./mvnw -pl api -am verify`.
- Useful: `./mvnw dependency:tree -Dincludes=group`, `versions:display-dependency-updates`, `-DskipTests` only locally, never in CI.

## Gradle
- Kotlin DSL, **version catalog** `gradle/libs.versions.toml` for versions, platforms/BOMs via `platform(...)`. Convention plugins in `build-logic/` for shared config instead of `allprojects {}`.
- Java toolchains: `java { toolchain { languageVersion = JavaLanguageVersion.of(25) } }` so the build is independent of the machine's JDK.
- Enable build cache and configuration cache (`org.gradle.caching=true`, `org.gradle.configuration-cache=true`); parallel on.
- `./gradlew dependencies --configuration runtimeClasspath`, `dependencyInsight --dependency x`, `./gradlew build --scan` when diagnosing.

## Dependencies
- Minimal and justified; check license, maintenance, CVEs (OWASP Dependency-Check or `osv-scanner`; Dependabot/Renovate). Align transitive versions with BOMs; exclude conflicts explicitly. Do not depend on internal JDK APIs.
- Lock or pin for reproducibility (Gradle dependency locking; Maven enforcer + versions).

## Reproducible, deployable artifacts
- Fat/uber JAR via framework plugin (Spring Boot `bootJar`/`spring-boot:repackage`) or layered JAR; container images with Buildpacks (`bootBuildImage`/`spring-boot:build-image`), Jib, or a multi-stage Dockerfile on a pinned JRE base (non-root user, `-XX:MaxRAMPercentage=75`, no secrets in layers).
- GraalVM native image only when startup/memory matter and libraries support it (reflection config, AOT); test the native binary in CI.
- Reproducible builds: fixed timestamps (`project.build.outputTimestamp`), no `SNAPSHOT` in release builds.

## CI order
`verify` (compile, unit, integration, static analysis, coverage) -> dependency scan -> build image -> publish only from tags. Cache `~/.m2` or `~/.gradle`. Matrix on the LTS JDKs you support.

## Upgrading the JDK
1. Bump the toolchain. 2. Run tests with `-Xlint:all` and `--illegal-access` surprises in mind. 3. Update libraries that bytecode-scan (ASM, Lombok, Mockito, ByteBuddy, Jacoco). 4. Read the JDK release notes' removed/deprecated sections.
