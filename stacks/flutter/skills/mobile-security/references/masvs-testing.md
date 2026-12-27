# OWASP MASVS/MASTG mapping and security testing

Read when: scoping a security review, producing evidence for a pen-test or compliance request, or building a security test plan for a Flutter app.
Targets: OWASP MASVS v2 (control groups below), MASTG. Source: mas.owasp.org (verify current numbering before citing control ids).

## MASVS v2 groups → Flutter actions

| Group | Intent | Flutter-specific checks |
|---|---|---|
| MASVS-STORAGE | no sensitive data at rest/leaks | `flutter_secure_storage` for tokens; no secrets in `SharedPreferences`, SQLite plain, logs, `print`, clipboard, screenshots (`FLAG_SECURE`, iOS blur on background); backups excluded (`android:allowBackup=false` or `dataExtractionRules`) |
| MASVS-CRYPTO | sound primitives | use platform Keystore/Keychain; package `cryptography`/`pointycastle`; no custom crypto, no ECB, no hard-coded keys/IVs; random from `Random.secure()` |
| MASVS-AUTH | authN/authZ | server enforces authorization; tokens short-lived, refresh rotated; biometrics via `local_auth` with `biometricOnly` + server-side step-up for sensitive actions; session timeout |
| MASVS-NETWORK | secure transport | TLS only; no cleartext; Network Security Config; ATS; pinning optional with backup pins; do not override `badCertificateCallback` |
| MASVS-PLATFORM | IPC, WebView, UI | exported components, deep link validation, WebView hardening, no sensitive data in notifications/previews, intent/URL scheme hijack resistance |
| MASVS-CODE | secure code & deps | analyzer, dependency audit, input validation, no debug flags, updated SDKs, `--obfuscate` |
| MASVS-RESILIENCE | tamper resistance (L2/R) | obfuscation, root/jailbreak/debugger/hook detection (advisory), integrity attestation (Play Integrity, App Attest), anti-repackaging |
| MASVS-PRIVACY | data minimisation, consent | privacy manifest, Data safety, ATT only if tracking, consent before analytics, deletion flows |

Profiles: L1 baseline for all apps; L2 defense-in-depth for banking/health/high-value; R resilience optional layer. Decide the profile in the threat model and record it.

## Threat model template (1 page)

Assets (tokens, PII, payment data, offline DB) · actors (stolen phone, malicious app, MITM on Wi-Fi, rooted user, reverse engineer, compromised backend/SDK) · entry points (deep links, push payloads, WebViews, clipboard, file import, QR) · controls · residual risk · owner. Revisit when adding payments, health data, new SDKs or a WebView.

## Test plan by technique

| Technique | Tools | Finds |
|---|---|---|
| Static (SAST) | `flutter analyze`, `dart pub deps`, `osv-scanner`/Dependabot, `gitleaks`/`trufflehog` secrets scan, MobSF on APK/IPA | secrets, vulnerable deps, manifest issues |
| Manifest/Info.plist audit | `aapt2 dump xmltree`, `apkanalyzer`, `plutil -p` | exported components, cleartext, debuggable, backup flags, ATS exceptions |
| Binary review | `apktool`, `jadx` (Java side), `blutter`/`reFlutter` (Dart AOT) | embedded keys/URLs, obfuscation level |
| Network | mitmproxy/Burp with system CA (debug build trusting user CA only via debug network config) | cleartext, missing pinning, token leakage |
| Dynamic | Frida/objection on rooted/jailbroken test device | root checks bypass, storage dump, hook of crypto |
| Storage dump | `adb run-as <pkg> ls files shared_prefs databases` (debug build), iOS filesystem via Xcode container download | plaintext secrets |
| Deep link fuzz | `adb shell am start -W -a android.intent.action.VIEW -d "myapp://x?..."`, `xcrun simctl openurl booted ...` | injection, auth bypass |
| Backend | OWASP API Top 10 tests | broken object-level auth, rate limits |
Flutter specifics: Dart code is AOT-compiled (no bytecode), but strings/endpoints are recoverable: treat every constant as public. Proxies may be ignored by Dart `HttpClient` (it doesn't use the system proxy by default): tests use `proxy` config or `ProxyManager`/ `HttpOverrides`, which is an app-side setting (verify per HTTP package).

## Evidence pack for reviewers

1. Threat model + MASVS profile.
2. SBOM: `dart pub deps --json`, Gradle `dependencies`, Pod/SwiftPM lock.
3. Scan outputs (dependency, secrets, MobSF).
4. Manifest/plist exports.
5. Test results table: control → test → result → ticket.
6. Release hardening config (obfuscation flags, R8 rules, signing, App Attest/Play Integrity decisions).

## CI security gates

```yaml
- run: gitleaks detect --no-banner --redact
- run: osv-scanner --lockfile=pubspec.lock       # verify pubspec.lock support in your version
- run: flutter analyze --fatal-infos
- run: ./gradlew :app:lintRelease                 # includes security lint (exported, cleartext)
```
Block on high/critical findings; track exceptions with expiry dates.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Pen-test finds API key in binary | `--dart-define` secret | proxy via backend; restrict key by app (package+SHA / bundle id) when third-party requires client key |
| Proxy sees no traffic | Dart ignores system proxy | configure `HttpClient.findProxy` in debug builds |
| Report flags "debuggable" | debug build tested | test release builds |
| Screenshot shows balance in app switcher | no privacy screen | `FLAG_SECURE` / blur overlay on `AppLifecycleState.inactive` |
| Claims "secure because obfuscated" | misunderstanding | obfuscation only slows reverse engineering |

## Checklist

- [ ] Profile (L1/L2/R) and threat model recorded
- [ ] Release build manifests, binaries and traffic tested
- [ ] Secrets/dependency scans in CI
- [ ] Findings ranked with owners and dates
