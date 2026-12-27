# Secure storage, TLS pinning, biometrics, crypto

Read when: choosing where to store tokens/keys, configuring certificate pinning, adding biometric unlock, WebView hardening or encrypting local data.
Targets: Flutter 3.50; packages `flutter_secure_storage`, `local_auth`, `cryptography` (verify versions and APIs with pub.dev).

## Storage decision

| Data | Store | Notes |
|---|---|---|
| Access/refresh tokens, DB encryption key | `flutter_secure_storage` (Android Keystore-backed EncryptedSharedPreferences/custom ciphers, iOS Keychain) | Android: `AndroidOptions(encryptedSharedPreferences: true)` (verify option names in current major); iOS: `IOSOptions(accessibility: KeychainAccessibility.first_unlock_this_device)` |
| User settings, non-sensitive flags | `shared_preferences` | plain |
| Structured private data | Drift/SQLite with SQLCipher (`sqlcipher_flutter_libs`, verify) or encrypted fields; key from secure storage | |
| Large files | app-private dir (`getApplicationSupportDirectory`), optionally encrypted (AES-GCM) | not external storage |
| Secrets for third parties | not on device: backend proxy | |
Rules: never log values; clear all on logout (secure storage `deleteAll`, DB, caches, cookies, image cache); handle Keychain survival across reinstall on iOS (store an install marker in prefs and wipe keychain on first run if absent); handle Android restore/backup (exclude secure storage files: `android:allowBackup="false"` or data extraction rules); handle Keystore failures (`PlatformException` → force re-login, not crash loop).

## TLS and pinning

Default TLS validation is mandatory. Decision:

| Choose | When |
|---|---|
| No pinning, standard CA validation | most apps |
| Pin SPKI hash of an intermediate/root CA | sensitive data, you control server issuance |
| Pin leaf public key with ≥2 backup pins | high risk; needs rotation process |
Pinning breaks silently on cert rotation if mismanaged: ship ≥1 backup pin, pin SPKI (public key) not the certificate file, monitor pin failures remotely, and keep a remote kill switch or short-lived pin sets.

Dio + SPKI pin (concept sketch; you implement the SPKI comparison or use a maintained package, verify):
```dart
final dio = Dio();
(dio.httpClientAdapter as IOHttpClientAdapter).createHttpClient = () {
  final c = HttpClient(context: SecurityContext(withTrustedRoots: true));
  c.badCertificateCallback = (cert, host, port) => false;   // never return true
  return c;
};
// Compare the SPKI SHA-256 of the presented chain against your pin set (placeholders):
// const pins = {'api.example.com': {'sha256/<primary-pin>', 'sha256/<backup-pin>'}};
```
Alternatives: Android Network Security Config `<pin-set expiration="2027-06-01">` (native stack only, not applied to Dart `dart:io` sockets: Dart uses its own TLS), packages such as `http_certificate_pinning`/`dio_certificate_pinning` (verify maintenance), or compare `X509Certificate` SPKI in `onBadCertificate`/`validateCertificate` (verify Dio API). Remember: Flutter's Dart networking bypasses Android's Network Security Config for pinning, so configure pinning in Dart (or use `cronet_http`/`cupertino_http` which use the platform stack and honour platform config: verify).

Development: debug flavor may trust a proxy CA through debug-only configuration; never ship `badCertificateCallback = (_, __, ___) => true`.

## Biometrics

```dart
final auth = LocalAuthentication();
if (await auth.canCheckBiometrics || await auth.isDeviceSupported()) {
  final ok = await auth.authenticate(localizedReason: 'Unlock your wallet',
      options: const AuthenticationOptions(biometricOnly: true, stickyAuth: true)); // verify options shape in current major
}
```
Biometric success is a local UI gate. For real protection bind a Keystore/Keychain key to biometrics (`flutter_secure_storage` iOS `accessControlFlags`, or native Keystore `setUserAuthenticationRequired(true)` via plugin) and require server step-up for payments. Provide a fallback (device credential), handle `lockedOut`, `notEnrolled`, invalidated enrolment (re-login).
Android 17: prefer `BiometricPrompt` via plugin; iOS: `NSFaceIDUsageDescription` required.

## Crypto

| Need | Do |
|---|---|
| Hash passwords | never client-side as the only measure; server uses argon2id/bcrypt |
| Symmetric | AES-256-GCM via `cryptography` (random 96-bit nonce per message, store nonce with ciphertext) |
| Key derivation | PBKDF2/Argon2 (`cryptography`), unique salt |
| Signatures/verification | verify server signatures (JWT with pinned JWKS) on the client only for offline modes |
| Random | `Random.secure()` |
| Never | roll own crypto, static IVs, MD5/SHA1 for security, keys in source |

## WebView

Use `webview_flutter`: `setJavaScriptMode(unrestricted)` only for trusted origins; `NavigationDelegate.onNavigationRequest` allowlist; no `addJavaScriptChannel` exposure to remote content; disable file access (Android settings `setAllowFileAccess(false)` through platform interface); clear cookies on logout; use Custom Tabs/`ASWebAuthenticationSession` (`flutter_web_auth_2`) for OAuth, never embedded WebView login.

## Screenshots, clipboard, previews

Android `FLAG_SECURE` (plugin `flutter_windowmanager`/`secure_application`, verify) for sensitive screens; iOS overlay on `inactive`. Disable autofill/suggestions on secrets (`enableSuggestions: false`, `autocorrect: false`, `obscureText`), clear clipboard after copy of secrets with a timer. Notifications: no sensitive content on lock screen (`visibility: private`).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Users logged out after Android update/restore | Keystore keys not restorable | catch decrypt errors → re-auth |
| App crash loop on `read` | corrupt encrypted prefs | wrap, delete store, re-login |
| Pin failures after cert renewal | pinned leaf | pin SPKI, backups, rotate with app releases ahead |
| Pinning "works" in tests but not release | NSC doesn't affect Dart | Dart-level pin |
| iOS keeps old tokens after reinstall | Keychain persists | first-run wipe |
| Biometric prompt unavailable on emulator | no enrolment | enrol in settings |

## Checklist

- [ ] Tokens in secure storage, cleared completely on logout
- [ ] No `badCertificateCallback` returning true; pinning decision recorded with rotation plan
- [ ] Biometric gate bound to server step-up for sensitive actions
- [ ] WebView allowlisted; OAuth through system browser sessions
