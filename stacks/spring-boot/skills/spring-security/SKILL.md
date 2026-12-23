---
name: spring-security
description: Use when securing Spring Boot apps with Spring Security 7: SecurityFilterChain, authentication, JWT/OAuth2 resource server, method security, CORS/CSRF, password encoding and security tests.
---
# Spring Security (Boot 4 / Security 7)

Spring Security APIs change between majors: compare with the version in the build and the official migration guide. Use the component-based `SecurityFilterChain` bean; `WebSecurityConfigurerAdapter` is gone.

## Baseline chain
```java
@Configuration @EnableMethodSecurity
class SecurityConfig {
    @Bean
    SecurityFilterChain api(HttpSecurity http) throws Exception {
        return http
            .csrf(csrf -> csrf.disable())                 // ONLY for stateless token APIs; keep on for cookie/session apps
            .sessionManagement(s -> s.sessionCreationPolicy(STATELESS))
            .authorizeHttpRequests(a -> a
                .requestMatchers("/actuator/health/**").permitAll()
                .requestMatchers("/api/admin/**").hasRole("ADMIN")
                .anyRequest().authenticated())            // default-deny
            .oauth2ResourceServer(o -> o.jwt(Customizer.withDefaults()))
            .build();
    }
}
```
- **Default deny**: end with `anyRequest().authenticated()` (or `denyAll()`), allow-list public paths.
- Keep CSRF protection for browser apps using cookies/sessions; disable only for stateless bearer-token APIs.
- Several chains with `@Order` and `securityMatcher` when API and web UI differ.

## Authentication
- Prefer an external IdP (OIDC: Keycloak, Auth0, Entra, Cognito) with the app as an **OAuth2 resource server** validating JWTs (`issuer-uri`/`jwk-set-uri`); map claims to authorities with a `JwtAuthenticationConverter`. Validate `iss`, `aud`, `exp`.
- Own login: `DelegatingPasswordEncoder` (`PasswordEncoderFactories.createDelegatingPasswordEncoder()`) / Argon2 or bcrypt; never custom hashing; lock/throttle after failures; no user-enumeration in error messages.
- Do not roll your own JWT creation unless you must; keep access tokens short-lived, rotate refresh tokens, store secrets in a vault.

## Authorization
- URL rules for coarse access, **method security** for domain rules: `@PreAuthorize("hasAuthority('orders:write')")`, `@PreAuthorize("@orderAccess.canView(#id, authentication)")`, `@PostAuthorize`. Check **ownership/tenant** in the service or query (`where owner_id = :userId`), not only roles.
- Use authorities/scopes (`SCOPE_x`) rather than hard-coded usernames.

## Web hardening
CORS via `CorsConfigurationSource` with explicit origins/methods (no `*` with credentials); security headers on by default (HSTS behind HTTPS, `Content-Security-Policy` for UIs); request size limits; rate limiting at the gateway or with Bucket4j; actuator endpoints restricted.

## Secrets
No credentials in `application.yml` committed to git; env vars or secret manager (Vault, cloud KMS); rotate on leak; separate keys per environment.

## Tests
`@WithMockUser` and `SecurityMockMvcRequestPostProcessors.jwt()`, `@WebMvcTest` with the security config imported. Test: unauthenticated -> 401, wrong role -> 403, other user's resource -> 403/404, CSRF behavior, CORS preflight. Add a test per new endpoint so a missing rule fails CI.
