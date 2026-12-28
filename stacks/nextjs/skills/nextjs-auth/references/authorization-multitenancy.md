# Authorization, roles and multi-tenancy in Next.js
Read when: implementing RBAC/ABAC, tenant isolation, resource ownership checks, admin areas, API keys or service-to-service auth in a Next.js app.
Targets: Next.js 16.x App Router; pattern-level guidance independent of the auth library. Postgres row-level security notes assume PostgreSQL 15+ (verify with your provider).

## Model first
| Concept | Example |
|---|---|
| Authentication | who is this? (session) |
| Authorization | may they do **this action on this resource**? |
| Roles | `owner`, `admin`, `member`, `viewer` (per tenant) |
| Permissions | `project:update`, `invoice:read` |
| Ownership/tenant | `resource.tenantId === session.tenantId` |
Check authorization at the **data access** point, not at route level only.

## Central policy
```ts
// server/policy.ts
import "server-only";
type Action = "read" | "update" | "delete" | "invite";
type Ctx = { user: { id: string; role: "owner" | "admin" | "member" | "viewer"; tenantId: string } };

const matrix = { owner: ["read","update","delete","invite"], admin: ["read","update","invite"], member: ["read","update"], viewer: ["read"] } as const;

export function can(ctx: Ctx, action: Action, resource: { tenantId: string; ownerId?: string }) {
  if (resource.tenantId !== ctx.user.tenantId) return false;                         // tenant boundary first
  if ((matrix[ctx.user.role] as readonly Action[]).includes(action)) return true;
  return action !== "delete" && resource.ownerId === ctx.user.id;                    // ownership exception (explicit)
}
export function assertCan(...args: Parameters<typeof can>) { if (!can(...args)) throw new ForbiddenError(); }
```
One policy module, unit-tested with a table of (role, action, resource) -> expected. Handlers/actions call `assertCan` after loading the resource through a tenant-scoped query.

## Tenant-scoped data access
```ts
export async function projectsFor(ctx: Ctx) { return db.projects.findMany({ where: { tenantId: ctx.user.tenantId } }); }
export async function getProject(ctx: Ctx, id: string) {
  const p = await db.projects.findFirst({ where: { id, tenantId: ctx.user.tenantId } });   // never findUnique({id}) alone
  if (!p) notFound();
  return p;
}
```
Make the unscoped query impossible: wrap the DB client in a factory that requires a tenant context (`dbFor(tenantId)`), or use Postgres RLS (`SET LOCAL app.tenant_id` per transaction + policies `USING (tenant_id = current_setting('app.tenant_id')::uuid)`), with the app connecting as a non-superuser role that doesn't bypass RLS. RLS is defense in depth, not a replacement for app checks. Connection pooling in transaction mode requires `SET LOCAL` inside the transaction.

## Tenant resolution
| Strategy | Notes |
|---|---|
| Subdomain `acme.app.com` | resolve in proxy/rewrite to `/[tenant]/...`; wildcard DNS/cert; cookie scope per host |
| Path `/t/acme/...` | simplest; `[tenant]` param; validate membership each request |
| Session-bound active tenant | user switches org; store `activeTenantId` in the session row, verify membership on switch |
Always verify the user is a member of the tenant derived from URL/host (never trust the param alone).

## Roles in sessions
Store `userId` in the session; load memberships/roles from DB (cached per request via `cache()`); avoid embedding roles in long-lived tokens (stale after demotion). For performance cache memberships with short TTL tagged `membership:${userId}` and invalidate on role change.

## Admin areas and impersonation
Separate route group `(admin)`, extra checks in DAL (`requireRole("admin")`), MFA required, audit log for every action, IP allowlist optionally at CDN. Impersonation: separate session flag with banner, read-only by default, logged, time-limited.

## API keys and machine auth
Issue random keys (`sk_live_` + 32 bytes base64url), store only a hash, show once, scope (permissions + tenant), rotate/revoke, rate limit per key, send via `Authorization: Bearer`. Verify in Route Handlers with constant-time compare. Webhook secrets per endpoint; sign outgoing webhooks (HMAC + timestamp).

## Forbidden vs not found
Return 404 for resources outside the caller's tenant (no existence leak); 403 for known-existing resources where the user lacks the permission and knowing is harmless. Be consistent per route family.

## UI authorization
Hide/disable controls using the same policy (`can`) computed on the server and passed as booleans; never rely on hidden UI. Server Components can call `can` and render conditionally; Client Components receive `canEdit` props.

## Audit and observability
Log `who, tenant, action, resource, decision, requestId` for sensitive operations; alert on repeated denials; store immutable audit rows; no PII beyond ids in logs.

## Testing authorization
Table-driven policy tests; integration tests for each Route Handler/action: no session -> 401/redirect, other tenant -> 404, insufficient role -> 403, valid -> success; property: iterate over all DAL functions asserting tenant scoping (code review checklist or lint rule banning `findUnique({ where: { id } })` on tenant tables).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| IDOR (`/orders/123` of another user) | query by id only | scope by owner/tenant in the query |
| Role change not applied | roles cached in session | load fresh/short TTL cache |
| Tenant from URL trusted | no membership check | verify membership each request |
| RLS ineffective | app connects as owner/superuser | non-bypass role; test with other tenant |
| Admin action reachable by crafted POST | UI-only hiding | `assertCan` in the action |
| Cached page shows another tenant's data | tenant not in cache key | pass `tenantId` arg or keep dynamic |

## Checklist
- [ ] One policy module with tests; used by every action/handler
- [ ] All tenant tables queried through tenant-scoped helpers (RLS as backup)
- [ ] 404 for foreign resources; audit log for sensitive actions
- [ ] API keys hashed, scoped, rotatable
- [ ] Cached data keys include tenant/user where relevant
