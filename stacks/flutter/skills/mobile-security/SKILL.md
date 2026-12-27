---
name: mobile-security
description: Use for auth, secrets, storage, permissions, network security, WebViews, deep links, logging/privacy and a pre-release security review.
---

# Mobile Security

Treat the client as untrusted and observable. Backend decides authorization.

## Checklist (review in this order)

1. **Secrets:** none in source, assets, `--dart-define` values shipped as secrets, or git history. Use a backend proxy for private keys. Rotate if leaked.
2. **Auth/session:** short-lived access token, refresh token in Keystore/Keychain secure storage, logout clears tokens, caches and DB, re-auth for sensitive actions, biometrics gate local UX only.
3. **Transport:** HTTPS only; no cleartext (`usesCleartextTraffic=false`, no ATS exceptions); certificate pinning only with a rotation plan; never disable TLS validation.
4. **Storage:** no sensitive data in plain preferences, logs, screenshots, clipboard, backups. Exclude sensitive files from backup. Use app-private directories.
5. **Input:** validate and sanitize; parameterized queries; length and type limits; never build SQL, paths or URLs from raw input.
6. **Deep links / intents:** validate every parameter; verified App Links/Universal Links; Android components `exported` only when needed and permission-guarded; PendingIntents immutable.
7. **WebView:** disable JS unless required; no file access; allowlist origins; no JS bridges to untrusted content.
8. **Permissions:** least privilege, request in context with rationale, handle denial and "don't ask again"; iOS usage strings for each; Android 17 contact/location pickers where available.
9. **Logging/privacy:** no tokens, PII, payment data in logs or crash reports; privacy manifest (iOS), Data safety (Play) accurate; consent where required.
10. **Hardening:** release builds only; obfuscation (`--obfuscate --split-debug-info`) as defense in depth, not security; root/jailbreak detection is advisory.
11. **Dependencies:** pinned, reviewed, minimal; check advisories before adding.

## Payments/entitlements

Client state is never proof. Server verifies receipts/webhooks; UI shows pending until confirmed; idempotency keys; audit trail.

## Output

Findings ranked blocker/major/minor with `path:line`, impact, concrete fix. Do not claim "secure"; list what was checked and what was not.


## References

| File | Read when |
|---|---|
| `references/security.md` | threat model, platform review lists, security test checklist |
| `references/masvs-testing.md` | MASVS mapping, test tooling, evidence pack, CI security gates |
| `references/storage-network-crypto.md` | secure storage, pinning, biometrics, crypto, WebView |
| `references/hardening-resilience.md` | obfuscation, R8, root detection, Play Integrity/App Attest |
