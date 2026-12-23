---
name: express-auth-security
description: Use when securing Express 5 APIs: authentication (sessions/JWT), authorization, helmet, CORS, rate limiting, input validation, cookies, CSRF, file uploads and secure error handling.
---
# Express authentication and security

## Baseline middleware (order matters)
```js
import express from "express";
import helmet from "helmet";
import cors from "cors";
import rateLimit from "express-rate-limit";

const app = express();
app.set("trust proxy", 1);                        // exact hop count for YOUR proxy; never `true` blindly
app.disable("x-powered-by");
app.use(helmet());
app.use(cors({ origin: ["https://app.example.com"], credentials: true }));
app.use(express.json({ limit: "100kb" }));
app.use("/auth", rateLimit({ windowMs: 15 * 60_000, limit: 20, standardHeaders: true }));
// routes...
app.use(notFound); app.use(errorHandler);         // last
```
Express 5: rejected promises and thrown errors in async handlers reach the error middleware automatically; keep one 4-argument error handler that maps errors to safe JSON and logs details server-side.

## Validation
Validate `req.body`, `req.params`, `req.query` with a schema (zod/valibot/ajv) in a small middleware; reject unknown fields where strictness matters; coerce types explicitly; cap array/string sizes. Express 5 changed `req.query` to a getter: do not assign to it, parse into your own object. Wildcard/path-regex route syntax changed in 5: check the migration guide when upgrading.

## Authentication
- **Sessions** (cookie): `express-session` or a framework alternative with a server store (Redis/DB; the default memory store is not for production), cookie flags `httpOnly`, `secure`, `sameSite: "lax"|"strict"`, rotate the session id on login (`req.session.regenerate`), idle and absolute timeouts, destroy on logout. Add CSRF protection (token or double-submit, `sameSite` helps but is not enough alone) for cookie-authenticated state-changing routes.
- **JWT** (APIs/mobile): verify signature **and** algorithm allow-list, `iss`, `aud`, `exp`; short-lived access tokens + rotated refresh tokens stored hashed server-side; keys from env/secret manager; no sensitive data in the payload; use a maintained library (`jose`).
- **Passwords**: `argon2` (or bcrypt with a sensible cost), never fast hashes; constant-time compare; throttle and lock on repeated failures; generic error messages to avoid user enumeration; breached-password check where feasible.
- Prefer an external IdP (OIDC) when available; use Passport strategies or `openid-client`.

## Authorization
Check permissions **per resource**, server-side, in the handler or service: `if (order.ownerId !== req.user.id) return 404/403`. Scope queries by owner/tenant (`WHERE owner_id = $1`). Centralize policies (a `can(user, action, resource)` function) and test them. Never trust client-sent roles or ids.

## Injection and output
Parameterized queries only; no string-built SQL/NoSQL operators from input (`$where`, `$ne` payloads: validate types); do not pass user input to `child_process`, `eval`, `new Function`, `fs` paths without strict allow-lists/`path.resolve` + prefix checks; escape output in templates; set correct `Content-Type`.

## Uploads
`multer` or streaming parsers with size/count limits, allow-listed MIME types verified by content (magic bytes), random filenames, store outside the web root or in object storage, virus scanning if user-shared, never serve uploads inline from your origin without `Content-Disposition`/CSP controls.

## Operational hygiene
Secrets in env/secret manager (never in git); `npm audit` and dependency updates; log auth failures and security events without tokens/passwords; return generic 500s; disable detailed errors in production (`NODE_ENV=production`); HTTPS at the proxy with HSTS (helmet); regular rotation of keys and sessions.

## Tests
For each protected route: no credentials -> 401, wrong user -> 403/404, invalid body -> 400, rate-limit -> 429, CORS preflight from an allowed and a disallowed origin, session fixation (id changes after login), CSRF rejected without a token.
