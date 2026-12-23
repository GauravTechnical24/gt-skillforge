---
name: dev-security
description: Use for a security review of code or config: secrets, authn/authz, input validation, injection, dependencies, transport, logging, data exposure.
---

# Security review

Assume the client is untrusted; the server decides authorization.

1. **Secrets:** none in source, bundles, public env vars (`NEXT_PUBLIC_*`, `VITE_*`, `EXPO_PUBLIC_*`, `--dart-define` are all public), or git history. Rotate if leaked.
2. **Authn/session:** short-lived tokens, httpOnly+Secure+SameSite cookies for web sessions, secure storage on mobile, logout invalidates server-side, rate limits on login.
3. **Authz:** check ownership/role on every server read and write (IDOR). Row-level rules where the DB supports them.
4. **Input:** validate type/length/shape at the boundary with a schema library; parameterized queries only; encode output; validate redirects and uploads.
5. **Transport:** HTTPS only, HSTS, strict CORS allowlist (never `*` with credentials), CSRF protection for cookie sessions.
6. **Dependencies:** lockfile committed, audit (`npm audit`, `pip-audit`, etc.), minimal and maintained, patch known CVEs.
7. **Logging/privacy:** no tokens, passwords, PII or payment data in logs, errors or analytics.
8. **Headers/config:** CSP, no debug mode in production, no verbose errors to clients.

Output: findings ranked blocker/major/minor with `path:line`, impact, concrete fix. List what was and was not checked; never declare "secure".
