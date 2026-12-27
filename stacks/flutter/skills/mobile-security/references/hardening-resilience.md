# Release hardening: obfuscation, R8, root detection, attestation

Read when: preparing a release build, deciding on tamper/root checks, configuring R8 keep rules, or integrating Play Integrity / App Attest.
Targets: Flutter 3.50, AGP 9 / R8, Xcode 27. Sources: docs.flutter.dev/deployment/obfuscate, developer.android.com/google/play/integrity, developer.apple.com (App Attest) (verify package APIs).

## Dart obfuscation

```bash
flutter build appbundle --release --obfuscate --split-debug-info=build/symbols/$VERSION
flutter build ipa      --release --obfuscate --split-debug-info=build/symbols/$VERSION
```
- Renames classes/members in the AOT snapshot; strings, constants and endpoints are not hidden. Defense in depth only.
- Keep symbols per build (needed by `flutter symbolize`, crash tools). `--split-debug-info` also shrinks size.
- Reflection-like name use (`runtimeType.toString()`, enum `name` in logs, `toString` as keys, `Type` serialization) changes under obfuscation: don't use them as identifiers or persisted keys. Enum `.name` and `byName` are safe (not obfuscated).
- Web: obfuscation not supported the same way (verify).

## Android R8

`proguard-rules.pro`: add narrow keep rules, not `-keep class **`:
```
-keep class com.example.app.model.** { *; }            # only if used via reflection/JNI
-keepclassmembers class * { @androidx.annotation.Keep *; }
-dontwarn javax.annotation.**
```
Flutter embeds default rules. Workflow: build release → run smoke tests → on crash `ClassNotFound/NoSuchMethod` add the specific rule → check `build/app/outputs/mapping/<flavor>Release/missing_rules.txt`. Upload `mapping.txt` to Play (AAB uploads it automatically if present) and Crashlytics/Sentry. `isShrinkResources = true`. Release must not be `debuggable`. Disable `android:allowBackup` for sensitive apps. `networkSecurityConfig` with `cleartextTrafficPermitted="false"`.

## iOS

Release config strips symbols (`STRIP_INSTALLED_PRODUCT=YES`, `Strip Style: All Symbols` for release; verify defaults). Disallow debugging in release (no `get-task-allow` in distribution profile). Bitcode is gone. App Transport Security default: no arbitrary loads.

## Root/jailbreak and tamper detection (advisory)

| Signal | Package/approach (verify maintenance) |
|---|---|
| Root/jailbreak | `freerasp` (Talsec) covers root, hooks, debugger, emulator, tamper, obfuscation-aware; `flutter_jailbreak_detection` basic; hand-rolled checks are bypassable |
| Debugger/emulator | same |
| Integrity | **Play Integrity API** (Android) and **App Attest/DeviceCheck** (iOS), verified on the server |
Policy design: never make client-side detection the only control. Server decides from attestation verdicts: `MEETS_DEVICE_INTEGRITY`, `MEETS_STRONG_INTEGRITY`, app recognized/licensed. Responses by risk: log + warn → limit sensitive features (payments, export) → block. Avoid blocking all rooted users for low-risk apps (accessibility tools, custom ROM users). Expect bypass (Frida, Magisk DenyList): attestation + server-side behaviour analytics beat local checks.

Play Integrity flow: client requests a token with a server nonce (`integrity` plugin or Pigeon/native `IntegrityManager`) → sends to backend → backend calls `decodeIntegrityToken` with Google credentials → decide. App Attest: generate key, attest with challenge, then assertions per request/session. Rate-limit and cache verdicts.

## Anti-fraud and abuse

Per-device rate limits, device binding of refresh tokens, replay protection (nonces/timestamps), login anomaly detection, CAPTCHA/Turnstile on signup, SMS OTP via Android 17-safe retriever APIs.

## Release hardening checklist items (build)

| Item | Check |
|---|---|
| Debug banner/logs | `kReleaseMode`/`assert` guarded; logger level warning |
| Dev menus | removed by const condition |
| Endpoints | prod only (`grep` binary strings for staging hosts) |
| Signing | upload key, not debug; iOS distribution profile |
| Permissions | only used; `READ_MEDIA_*`/location minimal |
| Components | `android:exported` explicit; no `debuggable` |
| 3rd-party SDKs | privacy manifest + Data safety consistent |
| Source maps/symbols | not in the shipped package; stored privately |

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Release-only crash after R8 | stripped reflective class | targeted keep rule |
| Crash traces useless | symbols lost | archive per build |
| Legit users blocked by root check | false positives | tiered response, server decision |
| Attestation always fails in testing | sideloaded/debug build | test with Play-distributed internal track |
| Obfuscated names appear in analytics | `runtimeType` used as event name | explicit constants |

## Checklist

- [ ] `--obfuscate --split-debug-info` and symbol archive in the release script
- [ ] R8 rules minimal and tested on release build
- [ ] Server-side attestation verification for high-risk actions
- [ ] No staging hosts/debug menus in the shipped binary
