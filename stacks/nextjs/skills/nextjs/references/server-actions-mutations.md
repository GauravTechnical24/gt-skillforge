# Server Actions, forms and mutations
Read when: writing mutations with Server Actions/Functions, handling forms with validation and pending UI, revalidating after writes, securing actions, or deciding between actions and route handlers.
Targets: Next.js 16.x, React 19.2 (`useActionState`, `useFormStatus`, `useOptimistic`), zod 4. Verify `serverActions` config keys in your minor.

## Rules
- A Server Action (`"use server"`) is a public POST endpoint, even if only your form calls it. Inside **every** action: authenticate, authorize the specific resource, validate input, then mutate.
- Use actions for mutations from your own UI; use Route Handlers for webhooks, public/mobile APIs, streaming responses or non-form clients.
- Actions run sequentially per client (queued): don't use them for parallel data reads. Reads belong in Server Components or cached functions.
- Return serializable results (`{ ok, errors }`), `redirect()` on success where navigation is the outcome, `revalidate`/`updateTag` before redirecting.
- Closures capture encrypted values, but never rely on that for secrets; pass ids as arguments and re-check access.

## Canonical action
```ts
// app/(app)/orders/actions.ts
"use server";
import { z } from "zod";
import { revalidatePath, updateTag } from "next/cache";
import { redirect } from "next/navigation";
import { requireUser } from "@/server/auth";

const Create = z.object({ sku: z.string().min(1), qty: z.coerce.number().int().min(1).max(100) });
export type CreateState = { errors?: Record<string, string[]>; message?: string; values?: Record<string, string> };

export async function createOrder(_prev: CreateState, fd: FormData): Promise<CreateState> {
  const user = await requireUser();                              // throws/redirects if unauthenticated
  const parsed = Create.safeParse(Object.fromEntries(fd));
  if (!parsed.success) return { errors: z.flattenError(parsed.error).fieldErrors, values: { sku: String(fd.get("sku") ?? "") } };
  if (!(await canOrder(user.id, parsed.data.sku))) return { message: "Not allowed" };   // resource-level authz
  const order = await db.orders.insert({ ...parsed.data, userId: user.id });
  updateTag(`orders:${user.id}`);                                // read-your-writes: expires immediately (actions only)
  redirect(`/orders/${order.id}`);                               // throws: keep outside try/catch
}
```
```tsx
"use client";
import { useActionState } from "react";
export function OrderForm() {
  const [state, action, pending] = useActionState(createOrder, {});
  return (
    <form action={action} noValidate>
      <label htmlFor="sku">SKU</label>
      <input id="sku" name="sku" defaultValue={state.values?.sku} aria-invalid={!!state.errors?.sku} aria-describedby="sku-err" />
      <p id="sku-err" role="alert">{state.errors?.sku?.[0]}</p>
      <button disabled={pending}>{pending ? "Saving…" : "Order"}</button>
      {state.message && <p role="status">{state.message}</p>}
    </form>
  );
}
```
Progressive enhancement: an action passed directly to `<form action>` from a Server Component works before hydration; with `useActionState` it also works pre-hydration when the action is a server function.

## Revalidation after writes
| Function | Use |
|---|---|
| `updateTag(tag)` | in Server Actions only; expires the tag so the next read is fresh immediately (read-your-own-writes) |
| `revalidateTag(tag, "max")` | stale-while-revalidate; also in Route Handlers; profile argument is required (single-arg is deprecated) |
| `revalidatePath(path)` | invalidate a route's cached output |
| `refresh()` (`next/cache`) | refresh uncached data of the current route from an action (verify exact API in your minor) |
| `redirect()` | navigate after the write |
Tag design: `orders`, `orders:${userId}`, `order:${id}`. Don't invalidate everything.

## Optimistic and pending UI
`useOptimistic` for immediate feedback (revert automatically after the action settles; the source of truth comes from revalidated data). `useFormStatus` in child components of the form for pending state. `useTransition` + `startTransition(() => action(args))` for non-form triggers (buttons). Global pending: `useLinkStatus` for navigation.

## Calling actions from events
```tsx
const [pending, start] = useTransition();
<button onClick={() => start(async () => { const r = await deleteOrder(id); if (!r.ok) toast(r.message); })}>Delete</button>
```
Errors thrown in actions bubble to the nearest error boundary: return expected errors instead.

## File uploads
`<input type="file" name="file">` + `FormData`; default body size limit for actions is 1 MB: raise via `experimental`/`serverActions.bodySizeLimit` (verify key name) only with care; better: presigned upload to object storage then save metadata via action. Validate type/size server-side.

## Security checklist for actions
- Authn + authz inside the action (never rely on layout/proxy only).
- Validate with a schema; reject unknown fields; bound sizes.
- CSRF: Next compares `Origin` to `Host`/`X-Forwarded-Host`; set `serverActions.allowedOrigins` when behind proxies/multiple domains.
- Don't return sensitive data in results; no secrets in closures.
- Rate limit sensitive actions (login, password reset, invites) by user/IP.
- Idempotency for payments/emails (`Idempotency-Key`, unique constraints).
- Log with user id and request id; not input payloads containing PII.
- Treat each exported function in a `"use server"` file as public: don't export helpers from action files (non-async exports error; sync helpers go elsewhere).

## Route Handler instead when...
External caller (webhook, mobile, third party), need custom status codes/headers/streaming, cacheable GET, OpenAPI contract. See the route-handlers reference.

## Testing
Test action functions directly (mock `requireUser`, `next/cache`, `next/navigation` redirect throws `NEXT_REDIRECT`): assert returned state and DB effects; E2E via Playwright for the form flow. Zod schemas unit-tested separately.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Action returns undefined / UI doesn't update | forgot return in `useActionState` reducer shape | always return state |
| Data stale after mutation | no `updateTag`/`revalidatePath` | invalidate matching tags |
| `updateTag` throws | called from Route Handler/Proxy | use `revalidateTag(tag, { expire: 0 })` there |
| Redirect not happening | `redirect()` in try/catch | rethrow or move outside |
| 403-like "Invalid Server Actions request" | Origin/host mismatch behind proxy | forward host headers; `allowedOrigins` |
| Inputs reset after error | React resets forms | return `values`; set `defaultValue` |
| Body too large | 1 MB default | direct-to-storage upload |

## Checklist
- [ ] Auth, authorization, validation in every action
- [ ] Expected errors returned, not thrown; redirect outside try/catch
- [ ] Targeted tag invalidation; `updateTag` for read-your-writes
- [ ] Pending/optimistic UI; no double submit
- [ ] Origin/allowedOrigins correct behind proxies
