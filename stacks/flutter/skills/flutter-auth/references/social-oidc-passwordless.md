# Social sign-in, OIDC, passwordless and backend mapping

Read when: adding Google/Apple sign-in, OIDC/OAuth2 PKCE flows, OTP or magic links, passkeys, or mapping flows to Laravel/Serverpod.
Targets: Dart 3.14, Flutter 3.50. Package APIs below change between majors; each snippet marked (verify) must be checked against the installed version's README before use. Never commit client secrets; only public client IDs belong in the app.

## Generic pattern

```
Provider SDK (Google/Apple/OIDC) → ID token or auth code (+ nonce / PKCE verifier)
   → POST /auth/<provider> to your backend → backend verifies with the provider → returns your session (access [+refresh])
```
Rules: generate and send a `nonce`; backend validates audience, issuer, expiry, nonce; link accounts by verified email only when the provider marks it verified; handle "email hidden" (Apple relay); store provider user id (`sub`) server-side.

## Google

```dart
// google_sign_in 7.x style (verify; the API was redesigned in 7.0: singleton + initialize + authenticate)
await GoogleSignIn.instance.initialize(serverClientId: const String.fromEnvironment('GOOGLE_SERVER_CLIENT_ID'));
final account = await GoogleSignIn.instance.authenticate();
final idToken = account.authentication.idToken;                         // send to backend
```
Setup: Android needs OAuth client with package name + SHA-1/SHA-256 (debug, release, Play signing); iOS needs reversed client ID URL scheme in Info.plist and `GIDClientID` (verify keys). Use the Android Credential Manager-backed flow where the package supports it. Sign out of the SDK on logout as well.

## Sign in with Apple

```dart
final cred = await SignInWithApple.getAppleIDCredential(
  scopes: [AppleIDAuthorizationScopes.email, AppleIDAuthorizationScopes.fullName],
  nonce: sha256ofString(rawNonce),                                        // send rawNonce to backend
);
// send cred.identityToken, cred.authorizationCode, rawNonce; name/email only on FIRST authorization → persist server-side
```
Requirements: Sign in with Apple capability in Xcode; on Android/web needs service ID + redirect URL via the package's web flow. Handle credential revocation (`getCredentialState` on app start, server notifications) and account deletion with token revocation at Apple (required when deleting accounts created with Apple).

## OIDC with PKCE (flutter_appauth)

```dart
final result = await FlutterAppAuth().authorizeAndExchangeCode(AuthorizationTokenRequest(
  const String.fromEnvironment('OIDC_CLIENT_ID'),
  'com.example.app:/oauthredirect',                                       // custom-scheme redirect, or https app link
  discoveryUrl: 'https://idp.example.com/.well-known/openid-configuration',
  scopes: ['openid', 'profile', 'email', 'offline_access'],
  promptValues: ['login'],                                                // optional
));                                                                        // (verify class/arg names)
await tokens.save(access: result.accessToken!, refresh: result.refreshToken);
```
- Android: `appAuthRedirectScheme` manifest placeholder in `build.gradle`; iOS: URL scheme in Info.plist.
- Public client + PKCE only; no client secret in the app. Use refresh tokens with rotation; request least scopes.
- Prefer exchanging with your backend (BFF) when the API is yours, so the app holds only your session.
- Logout: end-session endpoint (`endSession`) plus local clear.

## Passwordless: OTP

Flow: `POST /auth/otp/request {email}` (always 200, generic message) → user enters code → `POST /auth/otp/verify {email, code}`. UI: 6 fields or one field with `autofillHints: [AutofillHints.oneTimeCode]`, resend cooldown (30–60 s) timer from server `retry_after`, attempt limit messaging, paste support. SMS autofill: iOS automatic with hint; Android SMS User Consent API via plugin (verify) , no SMS-reading permission.

## Magic links

Email link `https://example.com/auth/verify?token=…` handled as an App Link (see routing skill). Token is single-use, short TTL, bound to the requesting device when possible (PKCE-like `code_verifier` stored in app). The route shows "Signing you in…", exchanges token with backend, then proceeds. Never log the URL; strip query after processing.

## Passkeys

Use platform credential managers (Android Credential Manager, iOS ASAuthorization) through a maintained Flutter plugin (verify availability and maturity) with a backend WebAuthn library (Laravel packages exist; Serverpod: custom endpoint/library: verify). Requires associated domains / assetlinks with `webcredentials`/`delegate_permission/common.get_login_creds`. Provide fallback (password/OTP) and account recovery.

## Laravel mapping

| Flow | Laravel side | Flutter side |
|---|---|---|
| Email/password | Sanctum `createToken`, throttle login, 422 messages | `POST /login` → token → secure store |
| Social | Socialite stateless with ID token verification (or custom verifier) | send provider ID token |
| OAuth2 / refresh | Passport (authorization code + PKCE, refresh tokens) | flutter_appauth or password-less own endpoint |
| Logout | delete current access token | `DELETE /logout` best effort |
| Email verification / reset | notification mails with signed URLs (deep link to app) | App Link route → call API with signature params |
Headers: `Accept: application/json`; abilities (token scopes) for least privilege; device name in token for revocation list UI.

## Serverpod mapping

Use Serverpod's auth modules for email, Google, Apple and other providers; the Flutter side uses their session manager and sign-in widgets/helpers. Module names and flows changed across recent major versions: read the current docs (docs.serverpod.dev) and keep the app behind the same `AuthRepository` interface. Endpoints can require login via `requireLogin` and scopes (verify). Session keys are stored by the session manager; still clear on logout.

## Error taxonomy for auth UI

| Failure | UX |
|---|---|
| Cancelled by user | no error |
| Network | retry banner |
| Provider unavailable (Play services missing) | hide/disable provider |
| Account exists with different provider | guide to the existing method; link flow after re-auth |
| Email unverified | verification screen with resend |
| 423/locked or 429 | countdown message |

## Testing

Abstract providers behind `SocialAuthGateway` interfaces; fake returning canned credentials; backend contract tests for token exchange; manual matrix: each provider × (new user, existing, cancelled, revoked) × (debug, release/Play-signed build).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Google sign-in works in debug only | release/Play signing SHA missing | add all fingerprints |
| Apple name/email missing second time | only provided on first auth | persist on first login |
| `DEVELOPER_ERROR` (Google) | wrong client ID / package | check console |
| OIDC redirect not caught | scheme mismatch / Android manifest placeholder | align scheme everywhere |
| Magic link opens browser | App Link unverified | assetlinks/AASA |
| Token accepted from wrong app | audience not validated | backend checks `aud` |

## Checklist

- [ ] Backend verifies provider tokens (aud, iss, exp, nonce)
- [ ] PKCE for OIDC; no secrets in the app
- [ ] Apple option present when other social logins exist; revocation handled
- [ ] Release-signing fingerprints/redirects registered
- [ ] Provider failures mapped to calm UX; tested matrix
