# React 19 forms: Actions, useActionState, useOptimistic, React Hook Form
Read when: building forms with `<form action>`, server functions, pending/optimistic UI, schema validation, or choosing React Hook Form vs native Actions.
Targets: React 19.2 (`useActionState`, `useFormStatus` from `react-dom`, `useOptimistic`), React Hook Form 7.x, zod 4 (verify versions).

## Choose
| Case | Pick |
|---|---|
| Framework with server functions (Next/Start/RR RSC), simple/medium forms | native `<form action>` + `useActionState` |
| Complex client forms: dynamic arrays, cross-field rules, wizards, instant validation | React Hook Form + schema resolver |
| Just a search/filter box | uncontrolled input + URL params |
One approach per project; share the same schema on server and client.

## Native Action form
```tsx
"use client";
import { useActionState } from "react";
import { useFormStatus } from "react-dom";

type State = { ok?: boolean; errors?: Record<string, string[]>; values?: Record<string, string> };

export function Signup({ action }: { action: (prev: State, fd: FormData) => Promise<State> }) {
  const [state, formAction] = useActionState(action, {});
  return (
    <form action={formAction} noValidate>
      <Field name="email" label="Email" type="email" autoComplete="email" defaultValue={state.values?.email} error={state.errors?.email?.[0]} />
      <Field name="password" label="Password" type="password" autoComplete="new-password" error={state.errors?.password?.[0]} />
      <Submit>Create account</Submit>
      {state.ok && <p role="status">Account created.</p>}
    </form>
  );
}
function Submit({ children }: { children: React.ReactNode }) {
  const { pending } = useFormStatus();            // must be rendered INSIDE the <form>
  return <button type="submit" aria-disabled={pending}>{pending ? "Saving…" : children}</button>;
}
```
```ts
// server action (framework-specific directive; validates + authorizes)
"use server";
export async function signup(_prev: State, fd: FormData): Promise<State> {
  const parsed = SignupSchema.safeParse(Object.fromEntries(fd));
  if (!parsed.success) return { errors: z.flattenError(parsed.error).fieldErrors, values: { email: String(fd.get("email") ?? "") } };
  await createUser(parsed.data);
  return { ok: true };
}
```
- Actions are async functions run in a transition: `isPending` available; errors thrown reach the nearest error boundary (return expected errors as state).
- React resets uncontrolled form fields after a successful action (React 19): re-supply `defaultValue` from returned `values` to preserve input on failure; never return passwords.
- `formAction` on individual buttons for multiple submit intents: `<button formAction={saveDraft}>`.
- Programmatic: `requestFormReset(form)`, `form.requestSubmit()`.
- `useActionState` state is keyed by the action identity and position; with SSR + server functions the form works before hydration (progressive enhancement) if the action is a server function passed directly.

## Optimistic UI
```tsx
const [optimistic, addOptimistic] = useOptimistic(messages, (cur, text: string) => [...cur, { id: crypto.randomUUID(), text, sending: true }]);
async function send(fd: FormData) {
  addOptimistic(String(fd.get("text")));          // shown immediately; reverts to real state when the action finishes
  await postMessage(fd);                           // server confirms -> parent `messages` updates (revalidate/refetch)
}
<form action={send}>…</form>
```
Optimistic state exists only during the transition; the source state must be updated by the server result or refetch. Mark pending items visually and handle failures (error toast + item removed automatically).

## Validation UX
- Validate on submit; after first failure validate on change/blur. Server is authoritative; client schema is for speed.
- Link errors: `aria-invalid`, `aria-describedby`, error text id; move focus to the first invalid field (or an error summary) after a failed submit (`useEffect` on `state.errors`).
- Disable submit via `aria-disabled` + ignore (keeps focus) while pending.
- Normalize inputs in the schema (`trim`, lowercase email) and display normalized values back.

## React Hook Form
```tsx
const form = useForm<z.input<typeof Schema>, unknown, z.output<typeof Schema>>({
  resolver: zodResolver(Schema), mode: "onTouched", defaultValues: { email: "", items: [] },
});
const { fields, append, remove } = useFieldArray({ control: form.control, name: "items" });
<form onSubmit={form.handleSubmit(async (v) => { const r = await save(v); if (!r.ok) form.setError("email", { message: r.message }); })} noValidate>
  <input {...form.register("email")} aria-invalid={!!form.formState.errors.email} />
```
- Uncontrolled by default (fast). Use `Controller`/`useController` only for controlled UI components.
- Subscribe narrowly: `useWatch({ name })`/`formState` fields read in render opt you into re-renders.
- Server errors -> `setError`; reset with `reset(serverValues)` after save.
- Compiler caveat: avoid `form.watch()` in render under the React Compiler (verify current guidance); prefer `useWatch`.
- Combine with server functions: `form.handleSubmit` then call the action with typed object (re-validate on server).

## Files, multi-step, arrays
`<input type="file">` with `FormData`; wizards: keep one schema per step + merged final schema, store step in URL; dynamic rows with stable ids (`fields[i].id` as key).

## Security
CSRF: framework Actions check Origin; for custom endpoints use SameSite cookies/tokens. Rate limit and bot-protect public forms; sanitize/encode on output; authorize the target resource in the action; limit upload size/type server-side; idempotency for payments.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `useFormStatus` always `pending: false` | used in the same component that renders `<form>` | child component inside the form |
| Inputs cleared after validation error | React resets form after action | return values and set `defaultValue` |
| Action runs but UI doesn't update | state not returned/revalidated | return state; revalidate data source |
| Double submissions | no pending guard | `aria-disabled` + ignore repeat; idempotency key |
| Optimistic item sticks | source state never updated | update source after server success |
| Type errors with transforms in RHF | single generic | use input/output generics shown above |
| Error not announced | no live region/focus | focus first error; `role="alert"` summary |

## Checklist
- [ ] Same schema validates client and server; server authorizes
- [ ] Pending UI via `useFormStatus`/`useActionState`; no double submit
- [ ] Field errors linked and focus managed; values preserved on failure
- [ ] Optimistic updates reconcile with server state
