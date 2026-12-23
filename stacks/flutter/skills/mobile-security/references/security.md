# Flutter Mobile Application Security Standard

This is an engineering checklist, not a certification or guarantee of security. Threat-model the actual product and verify current Android, Apple, Flutter, and backend requirements before release.

## 1. Security principles

- Minimize sensitive data collected, stored, transmitted, and retained.
- Assume the client device and client-side code can be inspected or modified.
- Enforce authorization and business invariants on the backend.
- Use least privilege for permissions and API scopes.
- Keep secrets out of the app binary and source repository.
- Log safely and design for incident response.

## 2. Threat model

For each feature identify:
- Assets: credentials, personal data, payment state, business records, private files.
- Actors: unauthenticated user, authenticated user, malicious user, compromised device, malicious network, compromised dependency.
- Entry points: API, deep link, WebView, file import, notification, clipboard, local database, platform channel.
- Impact: data disclosure, account takeover, unauthorized action, fraud, tampering, denial of service.
- Mitigations and residual risk.

## 3. Authentication and authorization

- Use established identity/OAuth/OIDC flows where appropriate.
- Validate identity tokens on the backend; never trust a decoded client token without signature/issuer/audience/expiry validation.
- Store refresh/access credentials using platform-backed secure storage where appropriate.
- Keep access-token lifetime and refresh rotation policy deliberate.
- Revoke sessions on logout/account compromise.
- Enforce object-level authorization on every backend resource.
- Do not treat hidden buttons or client route guards as access control.
- Protect against replay and duplicate high-impact requests where relevant.

## 4. Network security

- Use HTTPS/TLS for production APIs.
- Never disable certificate validation in production.
- Avoid custom certificate pinning unless the team can safely operate rotation and recovery; pinning can cause outages.
- Validate API response status, schema, and size.
- Apply request timeouts and cancellation where supported.
- Do not expose API secrets embedded in the mobile app; public client keys are not secrets.
- Use server-side rate limiting and abuse detection.

## 5. Local storage

- Preferences are not a secure vault.
- Keep tokens and encryption keys out of plain text preferences/files.
- Use secure storage backed by platform facilities where appropriate.
- Consider database encryption only when the threat model requires it; manage keys separately and safely.
- Exclude sensitive files from backups when required by product/privacy policy.
- Clear account-specific local data on logout or account removal according to retention rules.
- Avoid sensitive data in notifications, screenshots, app switcher previews, clipboard, and logs where relevant.
- Understand device compromise/root/jailbreak limitations; client-only protection cannot guarantee secrecy on a fully compromised device.

## 6. Android review

Verify current official Android guidance for:
- Minimum/target SDK and behavior changes.
- Runtime permissions and least-privilege permission requests.
- Exported activities/services/receivers/providers.
- Intent filters and deep-link validation.
- Network Security Configuration and cleartext traffic.
- PendingIntent mutability/immutability.
- Backup and data extraction rules.
- WebView JavaScript bridges and file access.
- Keystore usage and signing key custody.
- App links and verified domains.

Do not copy old manifest flags without checking current platform requirements.

## 7. iOS review

Verify current Apple guidance for:
- Keychain and Data Protection.
- App Transport Security.
- Privacy manifests and required-reason APIs where applicable.
- Usage descriptions for permissions.
- Universal links and URL handling.
- Entitlements and capability minimization.
- App sandbox and file protection.
- Backup behavior and sensitive file storage.
- StoreKit transaction verification and server notifications.
- App Store privacy disclosures and account deletion requirements.

## 8. WebView and deep links

- Load only trusted origins where possible.
- Disable unnecessary JavaScript, file access, mixed content, and navigation capabilities.
- Validate every message crossing a JavaScript/native bridge.
- Do not expose privileged native methods to untrusted content.
- Validate URL scheme, host, path, parameters, and authentication context.
- Never execute arbitrary commands or treat deep-link parameters as trusted instructions.

## 9. Dependencies and build pipeline

- Review package publisher, license, maintenance, source, transitive dependencies, and known vulnerabilities.
- Keep Flutter/Dart and dependencies patched on a controlled schedule.
- Protect CI secrets and signing credentials.
- Use least-privilege CI tokens.
- Separate debug/staging/release configuration.
- Verify release build obfuscation/symbol handling requirements; obfuscation is not encryption.
- Generate and retain signing/build provenance as required by the release process.

## 10. Security test checklist

- Unauthorized user cannot access protected API resources.
- User A cannot read or modify User B's records.
- Expired/revoked token is rejected.
- Duplicate/replayed create/payment requests are handled safely.
- Invalid payloads and oversized inputs are rejected.
- Deep links cannot bypass authentication/authorization.
- Sensitive values do not appear in logs, crash reports, analytics, or backups unexpectedly.
- Offline cache is cleared/partitioned correctly on account changes.
- Dependencies and release configuration are reviewed.
- Permission prompts occur only when the feature needs them.

Security review must include the backend and operational controls, not only Flutter source code.
