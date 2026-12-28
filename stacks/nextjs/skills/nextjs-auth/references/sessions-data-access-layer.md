# Next.js authentication: sessions and the data access layer
Read when: implementing login/logout/session handling in the App Router, choosing a library, structuring a Data Access Layer (DAL), or protecting pages, actions and handlers.
Targets: Next.js 16.x, React 19.2. Libraries (Auth.js/NextAuth v5, Better Auth, Clerk, WorkOS, Supabase Auth, Lucia-style custom): verify current status and Next 16 support in each project's docs. Official guide: nextjs.org/docs/app/guides/authentication.

## Choose
| Need | Pick |
|---|---|
| Fastest, hosted UI, orgs/MFA | Clerk / WorkOS / Auth0 / Supabase Auth |
| Self-hosted, TS, plugins (MFA, orgs, passkeys) | Better Auth (verify) |
| OAuth providers + adapters | Auth.js (v5 line; verify maintenance status) |
| Simple email+password, full control | custom sessions with `jose` + DB sessions |
Don't invent crypto: use a maintained library for OAuth/OIDC, passkeys, password hashing (argon2id), MFA.

## Session strategies
| | Database session | Stateless (signed/encrypted JWT cookie) |
|---|---|---|
| Revocation | immediate (delete row) | hard (short TTL + deny list) |
| Per-request cost | DB/Redis lookup (cache it per request) | none |
| Payload | id only | small claims only |
Default recommendation: opaque random session id in an `httpOnly; Secure; SameSite=Lax; Path=/` cookie, stored hashed in DB/Redis with `expiresAt`, rotated on login/privilege change; idle + absolute timeouts; `__Host-` prefix when possible.

## Minimal custom session (illustrative)
```ts
// server/session.ts
import "server-only";
import { cookies } from "next/headers";
import { cache } from "react";
import { createHash, randomBytes } from "node:crypto";

const COOKIE = "__Host-sid";
const hash = (t: string) => createHash("sha256").update(t).digest("hex");

export async function createSession(userId: string) {
  const token = randomBytes(32).toString("base64url");
  const expiresAt = new Date(Date.now() + 7 * 864e5);
  await db.sessions.insert({ id: hash(token), userId, expiresAt });
  (await cookies()).set(COOKIE, token, { httpOnly: true, secure: true, sameSite: "lax", path: "/", expires: expiresAt });
}
export const getSession = cache(async () => {                    // deduped per request
  const token = (await cookies()).get(COOKIE)?.value;
  if (!token) return null;
  const s = await db.sessions.findUnique({ id: hash(token) });
  if (!s || s.expiresAt < new Date()) return null;
  return { userId: s.userId };
});
export async function destroySession() {
  const token = (await cookies()).get(COOKIE)?.value;
  if (token) await db.sessions.delete({ id: hash(token) });
  (await cookies()).delete(COOKIE);
}
```
`cookies().set` only works in Server Actions and Route Handlers (not during render). Password hashing with `argon2` (or `@node-rs/argon2`) argon2id; constant-time compare; generic login errors; rate limit and lockout.

## Data Access Layer (DAL): the security boundary
```ts
// server/dal.ts
import "server-only";
export const requireUser = cache(async () => {
  const s = await getSession();
  if (!s) redirect("/login");
  const user = await db.users.findUnique({ id: s.userId });
  if (!user || user.disabled) redirect("/login");
  return user;
});
export async function getOrderForUser(id: string) {
  const user = await requireUser();
  const order = await db.orders.findFirst({ where: { id, userId: user.id } });    // scoped query = authorization
  if (!order) notFound();                                                         // 404 avoids leaking existence
  return toOrderDTO(order);                                                       // return only allowed fields
}
```
Rules: all data reads/writes go through the DAL; every DAL function authenticates and authorizes; return DTOs (never full rows with hashes/emails of others); mark with `server-only`; use `cache()` to dedupe `getSession`.

## Where to check
| Location | Purpose |
|---|---|
| `proxy.ts` | optimistic redirect when no session cookie (UX only; no DB calls) |
| Layout | shell (user menu); **don't** rely on it: layouts don't re-render on every navigation |
| Page / Server Component | call DAL which enforces auth |
| Server Action | `requireUser()` + resource authz + validation at the top |
| Route Handler | verify session/token per request |
| Client component | UI hints only |
Partial rendering/streaming means a parent check doesn't protect children rendered/cached separately: check where the data is read.

## Login flow
Server Action: validate -> lookup -> verify password (always do a hash to avoid timing leaks) -> `createSession` -> `redirect(next)` after validating `next` is a same-origin relative path. Logout: Server Action `destroySession()` then `redirect("/login")` (POST, CSRF-safe via Origin check). OAuth: use the library's route handlers; state/PKCE handled by it; link accounts by verified email only.

## Unauthorized/forbidden UX
`redirect("/login?next=...")` for unauthenticated; `notFound()` or a 403 page for forbidden. Next provides `unauthorized()`/`forbidden()` with `unauthorized.tsx`/`forbidden.tsx` behind `experimental.authInterrupts` (verify status in your minor).

## Caching and auth
Never cache user-specific output in shared caches: reading `cookies()` inside `"use cache"` is an error; pass the user id as an argument if you cache per-user data, or keep it dynamic under `Suspense`. Set `Cache-Control: private, no-store` on authenticated Route Handler responses.

## Security checklist
- Cookies: `httpOnly`, `Secure`, `SameSite=Lax` (Strict for admin), `__Host-` prefix, short idle timeout, rotate on login/role change, delete on logout.
- Passwords: argon2id; min length 12 preferred, check breached list, no composition theatre; MFA/passkeys available.
- Rate limit login/reset/signup; lock out progressively; generic errors; email verification; password reset tokens single-use, hashed, short-lived.
- CSRF: Server Actions Origin check; for custom POST handlers verify Origin or use tokens.
- Don't put secrets/PII in JWT payloads; validate `iss/aud/exp` and algorithm allowlist if using JWT.
- Log auth events (login, failure, reset) without secrets.

## Testing
Unit-test DAL authorization (user A cannot read B's order); E2E login via setup project storing cookies; test expired/revoked sessions, logout, next-param open redirect, role changes.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Protected page visible after logout via back button | cached page/bfcache | `Cache-Control: no-store` on authed pages as needed; revalidate on pageshow |
| Data leak through direct action call | auth only in layout/proxy | auth in action/DAL |
| `Cookies can only be modified in a Server Action or Route Handler` | set during render | move to action/handler |
| Open redirect | unvalidated `next` | allow only paths starting with `/` and not `//` |
| Session lookups per component | no dedupe | `cache()` |
| Admin check by client flag | trusting client | role from DB in DAL |
| Auth lib breaks after upgrade | peer mismatch | pin versions; read release notes |

## Checklist
- [ ] Opaque httpOnly session cookie, server-side revocation, rotation
- [ ] DAL enforces authn+authz and returns DTOs; `server-only` everywhere
- [ ] Every action/handler authorizes the resource
- [ ] Proxy only does optimistic redirects
- [ ] Rate limits, MFA path, safe redirects, audit logs
