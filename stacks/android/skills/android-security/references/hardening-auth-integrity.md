# Hardening, Credential Manager and Play Integrity

Read when: implementing sign-in with passkeys, securing exported components/WebView/intents, adding integrity checks, or doing a MASVS-style review. Targets androidx.credentials 1.6.x, Play Integrity API (standard requests) (verify versions).

## Credential Manager
```kotlin
dependencies { implementation(libs.androidx.credentials); implementation(libs.androidx.credentials.play.services.auth); implementation(libs.googleid) }
val cm = CredentialManager.create(ctx)
val req = GetCredentialRequest(listOf(
    GetPublicKeyCredentialOption(requestJsonFromServer),                    // passkey
    GetPasswordOption(),
    GetGoogleIdOption.Builder().setServerClientId(WEB_CLIENT_ID).setFilterByAuthorizedAccounts(true).setNonce(nonce).build()))
try { val res = cm.getCredential(activityContext, req); handle(res.credential) }
catch (e: GetCredentialCancellationException) { /* user dismissed */ }
catch (e: NoCredentialException) { /* offer sign-up / create passkey */ }
catch (e: GetCredentialException) { /* log type, show generic error */ }
```
- Use an **Activity** context. Request JSON for passkeys comes from your server (WebAuthn options with challenge); send the response back and verify server-side (origin, challenge, RP ID).
- Digital Asset Links: host `/.well-known/assetlinks.json` with `delegate_permission/common.get_login_creds` for the RP domain and your signing cert SHA-256.
- Registration: `CreatePublicKeyCredentialRequest(json)`; after password sign-up offer `CreatePasswordRequest`; keep a non-passkey recovery path.
- Google ID token: server validates signature, `aud`, `iss`, `exp`, and `nonce`; never trust the client-decoded token.
- Sign-out: `cm.clearCredentialState(ClearCredentialStateRequest())`.

## Manifest and component audit
| Check | Command / action |
|---|---|
| Every component with `<intent-filter>` has `exported` set deliberately | `./gradlew lintRelease` (ExportedActivity etc.) |
| Internal components `exported="false"` | review merged manifest in Studio |
| Exported provider uses `readPermission/writePermission`, `grantUriPermissions` limited | |
| `debuggable` false, `allowBackup` false, `usesCleartextTraffic` false | |
| Permissions minimal; dangerous ones requested in context | |
| Custom permission `protectionLevel="signature"` for inter-app APIs | |
| Task hijack: `launchMode`/`taskAffinity` default | StrandHogg-style protection: avoid `singleTask` with empty affinity on sensitive activities |
Verify merged manifest: `./gradlew :app:processReleaseMainManifest` then read `build/intermediates/merged_manifests/`.

## Intent and URI safety
```kotlin
val target = intent.getParcelableExtra<Intent>("next")   // untrusted
// do NOT: startActivity(target).  Allow-list: component, action, data host.
val uri = intent.data ?: return finish()
require(uri.scheme == "https" && uri.host == "example.com")
```
- Don't read files from `Uri`s without checking `uri.authority`/canonical path; guard against `../` with `File.canonicalPath` starts-with base dir.
- Use `ContentResolver.openInputStream` with size limits for incoming shared files; scan MIME.
- Share out with `FileProvider` + `FLAG_GRANT_READ_URI_PERMISSION`.

## WebView
```kotlin
webView.settings.apply { javaScriptEnabled = false; allowFileAccess = false; allowContentAccess = false; safeBrowsingEnabled = true }
```
Enable JS only for your own HTTPS origins; override `shouldOverrideUrlLoading`/use `WebViewClient` allow-list; `WebViewCompat.addWebMessageListener(webView, "bridge", setOf("https://app.example.com"), listener)` instead of `addJavascriptInterface`; load local content via `WebViewAssetLoader`; for OAuth prefer Custom Tabs (`androidx.browser`) with PKCE; clear cookies on logout (`CookieManager.removeAllCookies`).

## Play Integrity (standard API)
Flow: app warms up `StandardIntegrityManager.prepareIntegrityToken(cloudProjectNumber)` -> per sensitive action request a token with `requestHash` = SHA-256 of the action payload -> send token to your backend -> backend calls `decodeIntegrityToken` (Google server) -> checks `requestDetails.requestHash`, `appIntegrity.appRecognitionVerdict == PLAY_RECOGNIZED`, `deviceIntegrity.deviceRecognitionVerdict` contains `MEETS_DEVICE_INTEGRITY`, `accountDetails.appLicensingVerdict` if licensing matters.
- Verification only on the server; rate-limit and expect quota (default 10k/day, verify); handle errors (`INTEGRITY_TOKEN_PROVIDER_INVALID` -> re-prepare, network -> retry with backoff).
- Decide policy per risk: soft-fail (log/step-up) for most; hard-block only for fraud-critical flows; false positives exist (custom ROMs, older devices).
- Not a replacement for authN/authZ, nor protection against a user with a valid device acting maliciously. Firebase App Check wraps Play Integrity for Firebase/own backends.

## Reverse-engineering resistance (proportionate)
R8 obfuscation, no secrets, tamper checks via Play Integrity, root/hook detection only as soft signal. Commercial RASP only for banking/payment class apps.

## Play data safety and policy
- Data safety form must match SDK behavior: inventory collected/shared data (analytics, crash, ads IDs); check SDK docs; update on every SDK change.
- Account deletion: in-app path + web link declared in Play Console (required for apps with accounts).
- Target API requirement and Photo/Video permission, SMS/Call log, background location, `QUERY_ALL_PACKAGES`, `MANAGE_EXTERNAL_STORAGE` need Play declarations: avoid unless core.
- Use the Photo Picker (`PickVisualMedia`) and `ACTION_OPEN_DOCUMENT` instead of broad media permissions.

## MASVS review order
STORAGE -> CRYPTO -> AUTH -> NETWORK -> PLATFORM (components, WebView, IPC) -> CODE -> RESILIENCE -> PRIVACY. Tools: MobSF (static), `adb`/Frida in a test device (dynamic), `apkleaks`/gitleaks for secrets, `./gradlew dependencyCheck`/OSV scanner.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Credential Manager `NoCredentialException` on emulator | no Google account/passkey provider | sign in on device; test physical |
| Passkey create fails "RP ID mismatch" | assetlinks missing/wrong cert | add Play App Signing SHA-256 too |
| Integrity verdict empty | wrong cloud project number or app not on Play | link project in Play Console; use internal track |
| Open redirect/Intent redirection finding | forwarding extras | allow-list; never launch extra intents |
| WebView XSS to native | JS bridge exposed to remote content | web message listener with origin allow-list |

## Checklist
- [ ] Sign-in verified server-side; passkey RP and assetlinks set
- [ ] Merged manifest reviewed; lint security clean
- [ ] WebView locked down; intents validated
- [ ] Integrity verdicts validated on backend with request hash
- [ ] Data safety form matches SDKs
