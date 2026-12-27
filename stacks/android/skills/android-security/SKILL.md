---
name: android-security
description: Use for Android app security: Keystore and encrypted storage, biometrics, Credential Manager and passkeys, WebView, intents and exported components, Play Integrity, OWASP MASVS review.
---

# Android security

## Quick rules
- Threat model first: assume rooted devices, repackaging, traffic interception and malicious co-installed apps. Never rely on client-side secrets.
- No API keys/secrets in code, `BuildConfig`, resources or `google-services.json` that grant privileged access. Anything shipped can be extracted; use server-side proxies and per-user tokens.
- Tokens/keys: Android Keystore (hardware-backed, StrongBox where available) wraps data keys; store ciphertext in DataStore/Room/file. `EncryptedSharedPreferences`/`EncryptedFile` (security-crypto) are deprecated: prefer Keystore + Tink (verify current guidance).
- Biometrics: `BiometricPrompt` with `CryptoObject` bound to a Keystore key (`setUserAuthenticationRequired(true)`, `setInvalidatedByBiometricEnrollment(true)`) so success unlocks a key, not just a boolean.
- Sign-in: Credential Manager (passkeys, passwords, Sign in with Google); no custom password UIs with autofill hacks; server verifies ID tokens/assertions.
- Manifest: `android:exported` explicit on every component with an intent filter; non-exported by default; permission-protect exported ones (`signature`-level for first-party apps).
- Intents: explicit intents for internal work; `PendingIntent.FLAG_IMMUTABLE`; validate all incoming extras/URIs; never `startActivity` on an intent extracted from an extra (intent redirection).
- Files: `FileProvider` for sharing, never `file://` or `MODE_WORLD_READABLE`; scoped storage; `Uri` permission grants minimal and temporary.
- WebView: `javaScriptEnabled` only when needed, `allowFileAccess=false`, no `addJavascriptInterface` with untrusted pages, restrict origins (`WebViewAssetLoader`, Safe Browsing on), no `setWebContentsDebuggingEnabled` in release.
- Network: TLS only via Network Security Config, no custom trust-all, optional pinning with backup pin; no secrets in URLs or logs.
- Logging/clipboard/screenshots: no PII or tokens in logs (strip `Log.d` in release or use a release tree); `FLAG_SECURE` on sensitive screens; `setTextIsSelectable` off for secrets; `importantForAutofill` configured.
- Backup: `android:allowBackup="false"` or `dataExtractionRules` that exclude secrets/DB.
- Dependencies: pin versions, run dependency scanning (OSV, Dependabot), review SDK permissions/data collection before adding SDKs.
- Integrity: Play Integrity API verified on your backend (nonce bound to the request) for high-risk actions; treat as a signal, not a guarantee; never verify on device.
- Release hardening: R8, `debuggable=false`, no test endpoints, remove debug menus, signing key protection.
- Verify with OWASP MASVS/MASTG checklist; run Android Lint security checks and a mobile SAST scan in CI.

## Decision table
| Data | Where |
|---|---|
| Access/refresh tokens | Keystore-wrapped key + app-private storage; short-lived access token |
| User preferences | DataStore (plaintext OK) |
| PII/medical/financial cache | Room with SQLCipher or Keystore-encrypted fields; minimal retention |
| Secrets for third-party APIs | server side |
| Cryptographic keys | generate in Keystore, non-exportable |

## References
| File | Read when |
|---|---|
| `references/keystore-storage-biometrics.md` | encrypting data, key generation, biometric-bound keys, token storage, backup rules |
| `references/hardening-auth-integrity.md` | Credential Manager, WebView/intent/manifest hardening, Play Integrity, MASVS review, Play data safety |
