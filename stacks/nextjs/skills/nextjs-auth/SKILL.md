---
name: nextjs-auth
description: Use for authentication and authorization in Next.js 16: sessions and cookies, a data access layer, protecting pages/actions/handlers, proxy checks, RBAC, multi-tenancy and API keys.
---

# Next.js authentication and authorization

## Quick rules
- Use a maintained library or provider for OAuth/OIDC, passkeys, MFA and password hashing (argon2id); never hand-roll crypto. Verify the library's Next 16 support and maintenance status.
- Sessions: opaque random id in an `httpOnly; Secure; SameSite=Lax` cookie (`__Host-` prefix), stored hashed server-side with idle and absolute expiry; rotate on login and privilege change; revoke on logout. Keep JWT payloads tiny and short-lived if used.
- `cookies().set/delete` only works in Server Actions and Route Handlers, not during render.
- Put all data access behind a Data Access Layer: `import "server-only"`, each function authenticates and authorizes, queries are scoped by owner/tenant, returns DTOs with only allowed fields; dedupe `getSession` per request with `cache()`.
- Check authorization where data is read or mutated: Server Components via the DAL, every Server Action, every Route Handler. Layouts don't re-run on every navigation and proxy is not a data boundary.
- `proxy.ts` may redirect when the session cookie is absent (optimistic, no DB calls); never the sole check.
- Unauthenticated: `redirect("/login?next=...")` with `next` validated as a relative path (not `//`); forbidden resources in another tenant: `notFound()`.
- Central policy module `can(ctx, action, resource)` with table-driven tests; the tenant check comes first.
- Multi-tenant: resolve tenant from host/path, verify membership every request, scope every query by `tenantId` (RLS as defense in depth with a non-bypass DB role), include tenant/user in cache keys.
- Roles are loaded fresh (or short-TTL cached with tag invalidation), not frozen in long-lived tokens.
- API keys: random, hashed at rest, scoped, shown once, rotatable, rate-limited; constant-time comparison.
- Rate-limit login, signup, reset; generic error messages; single-use hashed reset tokens; audit-log sensitive actions.
- Don't cache user-specific output in shared caches; authed handler responses use `private, no-store`.
- Test: no session, other tenant (404), insufficient role (403), expired/revoked session, open-redirect attempts.

## Decision table
| Need | Pick |
|---|---|
| Hosted UI, orgs, MFA fast | Clerk/WorkOS/Auth0/Supabase Auth |
| Self-hosted TS with plugins | Better Auth (verify) |
| OAuth with adapters | Auth.js (verify status) |
| Simple email+password | DB sessions + argon2id |

## References
| File | Read when |
|---|---|
| `references/sessions-data-access-layer.md` | session design, cookie flags, DAL pattern, login/logout flow, where to check auth |
| `references/authorization-multitenancy.md` | RBAC/ABAC policy, tenant isolation, RLS, API keys, admin/impersonation, authz tests |
