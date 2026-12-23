---
name: express
description: Use for Express.js 5 APIs: app structure, routing, async errors, validation, auth middleware, security headers, rate limiting, testing, v4 to v5 migration.
---

# Express 5

- **Version:** Express 5.x is the npm default (5.1+; 5.2.x seen); needs Node ≥18, use Node 24/26 LTS. Express 4 is maintenance-only (EOL "no sooner than" 2026-10-01): migrate. Migration: `npx codemod@latest @expressjs/v5-migration-recipe`, then review: `req.param()` removed, `res.sendfile`→`sendFile`, path syntax uses path-to-regexp 8 (named wildcards, no bare `*`/regex groups), `req.body` is `undefined` unless a body parser ran, status must be a valid integer.
- **Async:** Express 5 forwards rejected promises/thrown errors from async handlers to error middleware: no try/catch wrapper libraries needed.
- **Structure:** `app.ts` (build the app, no `listen`), `server.ts` (listen + shutdown), `routes/` (thin), `services/` (logic), `repositories/` (DB), `middleware/`, `schemas/` (validation). Export the app for tests.
- **Middleware order:** request id/logging → `helmet()` → CORS (explicit origin allowlist) → body parsers with size limits (`express.json({ limit: "100kb" })`) → rate limiting → auth → routes → 404 → error handler (4 args, last).
- **Validation:** parse `body/query/params` with a schema (Zod/Valibot) in middleware; reject with 400 and field errors; never pass raw input to DB/shell/fs.
- **Auth:** verify session/JWT in middleware; check resource ownership in the service layer; httpOnly+Secure+SameSite cookies for browser sessions; CSRF protection when using cookies; hash passwords with argon2id/bcrypt; rate-limit auth routes.
- **Errors:** typed `AppError` with status + code; the error handler hides internals in production; log with the request id.
- **Security:** `app.disable("x-powered-by")` (or helmet), `trust proxy` set correctly behind a proxy, no stack traces to clients, `Content-Type` checks, limit uploads.
- **Tests:** supertest against the exported app with a real test database; cover 400/401/403/404/409/500 paths.
Follow REST conventions consistently (status codes, error shape, pagination) and use `dev-security` for review.
