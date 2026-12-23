---
name: react-forms-ui
description: Use when building React forms and interactive UI: controlled/uncontrolled inputs, React Hook Form and zod, server actions forms, accessibility, optimistic UI, loading/error states and component APIs.
---
# React forms and UI patterns

## Forms
- Pick one approach per project: **React 19 form actions** (`<form action={fn}>`, `useActionState`, `useFormStatus`, `useOptimistic`) for framework-integrated forms; **React Hook Form + zod** (`zodResolver`) for complex client-side forms. Do not hand-roll state for every field in big forms.
- Uncontrolled inputs (read at submit through `FormData`) are simplest and fastest; use controlled inputs only when the UI must react to each keystroke.
```tsx
function Signup() {
  const [state, action, pending] = useActionState(signupAction, { errors: {} });
  return (
    <form action={action} noValidate>
      <label htmlFor="email">Email</label>
      <input id="email" name="email" type="email" autoComplete="email"
             aria-invalid={!!state.errors.email} aria-describedby="email-err" required />
      <p id="email-err" role="alert">{state.errors.email}</p>
      <button disabled={pending}>{pending ? "Saving..." : "Sign up"}</button>
    </form>
  );
}
```
- **Validate twice**: client for UX, server for truth (same zod schema shared where possible). Never trust the client; authorize in the action/handler.
- Accessibility: a visible `<label>` per input, error text linked with `aria-describedby`, `aria-invalid`, focus the first error after submit, `autoComplete` and correct `type`/`inputMode`, buttons are `<button>` (not clickable divs), disabled states do not hide errors.
- Prevent double submits (pending state), keep user input on failure, show success and error clearly, support Enter to submit.

## Async UI states
Every data-driven view handles **loading, empty, error, success** (and partial/stale). Skeletons for layout stability; `Suspense` boundaries + error boundaries at meaningful seams; retry actions for recoverable errors. Optimistic updates (`useOptimistic` or the query library's `onMutate`) must roll back on failure and reconcile with the server response.

## Component API design
- Small, focused components; props are the contract: required vs optional, discriminated-union props for variants, `children` for composition, `ComponentProps<"button">` spread for native attributes, `ref` as a prop in React 19.
- Prefer composition (compound components, slots via props) over boolean-prop explosions. Lift state only as far as needed; colocate otherwise. Context for truly shared, low-frequency values.
- Lists: stable keys (ids, not indexes, when order changes). Avoid derived state in `useState`: compute during render. Effects only for syncing with external systems (subscriptions, DOM APIs), not for data flow.
- Styling: follow the repo (Tailwind, CSS Modules, CSS-in-JS); tokens for color/space; respect `prefers-reduced-motion` and color scheme.

## Libraries
Headless accessible primitives (Radix, React Aria, Base UI) for dialogs, menus, comboboxes instead of custom focus-trap code; date pickers and rich-text editors from maintained libraries. Check each for React 19 support before adding.

## Testing
React Testing Library: interact like a user (`userEvent`), query by role/label, assert on visible outcomes; test error and loading states; one accessibility check per screen (`jest-axe`/Playwright axe).
