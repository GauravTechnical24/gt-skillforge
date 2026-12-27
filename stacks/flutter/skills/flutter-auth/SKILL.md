---
name: flutter-auth
description: Use for Flutter authentication: login/signup/logout, session restore, Riverpod auth state with router guards, social/OIDC sign-in, biometrics, account deletion, and Laravel or Serverpod backend auth.
---

# Flutter Authentication Flows

Targets: Riverpod 3, go_router 18, flutter_secure_storage, dio, `google_sign_in`, `sign_in_with_apple`, `flutter_appauth`, `local_auth` (verify each package's current major and API with pub.dev; several changed recently).

## Quick rules

- Auth state is a sealed type (`Unknown`, `Authenticated(user)`, `Unauthenticated`) owned by one `AsyncNotifier`/provider; the router and every user-scoped provider derive from it.
- Boot: show splash while restoring the session (read secure storage, validate/refresh token); only then route. Never flash login for a signed-in user.
- Tokens in secure storage only; access token in memory; refresh single-flight (see networking). Never log tokens; never put them in URLs, push payloads or analytics.
- Server decides authorization on every request. Client role checks only hide UI.
- Logout = revoke on server (best effort), unregister push token, purge local user data, invalidate providers, navigate to login. Make it idempotent and work offline.
- Handle session expiry mid-use: save draft state, route to login with `from`, restore after login.
- Use the system browser/ASWebAuthenticationSession/Custom Tabs for OAuth/OIDC (flutter_appauth, PKCE); never embed credentials flows in a WebView.
- Social login: if the app offers third-party sign-in on iOS, also offer Sign in with Apple (or an equivalent privacy-preserving option) per App Store guideline (verify current 4.8 wording). Send the provider ID token/auth code to your backend and exchange it for your own session; never trust client-side identity alone.
- Account deletion must be available in-app (App Store 5.1.1(v), Play data deletion policy) and delete server data; test it end to end.
- Brute-force safety is the backend's job (throttling, lockout); client shows generic errors ("email or password incorrect"), no user enumeration.
- Biometrics unlock a locally stored session/key; they are not an authentication factor to the server by themselves unless backed by a key-bound challenge.
- Test: restore with valid/expired/invalid tokens, offline start, concurrent 401s, logout during in-flight requests, account switch isolation.

## Decision table

| Need | Use |
|---|---|
| Email + password with own backend | repository + token store; Laravel Sanctum token or Serverpod auth module |
| Social login | provider SDK → ID token → backend exchange |
| Enterprise / OIDC / Keycloak / Auth0 | flutter_appauth (PKCE, discovery URL) |
| Passwordless (OTP/magic link) | OTP field with `oneTimeCode` autofill; magic link via app links to `/auth/verify?token=` (one-time, short TTL) |
| Passkeys | platform credential APIs through a maintained plugin (verify) + backend WebAuthn |
| Re-auth for sensitive actions | `local_auth` prompt or password re-entry, server-side step-up token |
| Guest mode | `Authenticated(isGuest: true)` with limited routes; merge on signup |

## References

| File | Read when |
|---|---|
| `references/auth-state-and-session.md` | auth notifier, boot restore, router integration, logout/purge, multi-account, session expiry UX, tests |
| `references/social-oidc-passwordless.md` | Google/Apple sign-in, OIDC with PKCE, OTP/magic links, passkeys, Laravel Sanctum/Passport and Serverpod backend mapping |
| `references/biometrics-and-account-lifecycle.md` | biometric unlock, step-up auth, app lock, email verify/reset flows, account deletion, store compliance |
