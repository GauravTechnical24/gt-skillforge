---
name: react-forms-ui
description: Use when building React forms and UI: form Actions with useActionState/useOptimistic, React Hook Form + zod, validation UX, component API design, composition and headless UI libraries.
---

# React forms and UI patterns

## Quick rules
- One form approach per project: React 19 Actions (`<form action>`, `useActionState`, `useFormStatus`, `useOptimistic`) for framework/server-function forms; React Hook Form + schema resolver for complex client forms (dynamic arrays, cross-field rules, wizards).
- Prefer uncontrolled inputs read via `FormData`; controlled only when the UI reacts to each keystroke.
- Same schema validates on client and server; the server is authoritative, authorizes the target resource and rate-limits.
- `useFormStatus` must be rendered in a child inside the `<form>`; guard double submit with `aria-disabled` plus ignore; idempotency keys for payments.
- React resets uncontrolled fields after a successful action: return `values` (never passwords) and set `defaultValue` to preserve input on failure.
- Expected failures are returned as state; thrown errors reach the error boundary.
- Optimistic UI via `useOptimistic` or the query library; reconcile with server state and handle failure.
- Accessibility: visible labels (`useId` for ids), `aria-invalid` + `aria-describedby`, focus the first invalid field or an error summary after failed submit, `autoComplete`, correct `type`/`inputMode`, real `<button>`s.
- Every data view has loading, empty, error and success states; `Suspense` + error boundaries at layout seams.
- Component props: pass native props through (`React.ComponentProps<"button">`), union variants not boolean flags, controlled + uncontrolled (`value`/`onValueChange`/`defaultValue`), `ref` as a prop, `className` merged last.
- Compose with children/slots/compound components; never define components inside components.
- Use headless primitives (Radix, React Aria, Base UI) or native `dialog`/`popover` for overlays, menus, comboboxes; check React 19 support before adding.
- Styling follows the repo (Tailwind + variants helper, CSS Modules, zero-runtime); expose `data-*` state attributes; tokens only.
- Test with Testing Library: role/label queries, `userEvent`, one axe check per screen (see react-testing).

## Decision table
| Case | Use |
|---|---|
| Simple/medium form with server function | native Action |
| Large dynamic client form | React Hook Form + zod |
| Search/filter | uncontrolled input + URL params |
| Overlay/menu/combobox | headless library or native |

## References
| File | Read when |
|---|---|
| `references/forms-actions.md` | Actions, `useActionState`, optimistic UI, React Hook Form patterns, validation UX, security |
| `references/component-patterns.md` | prop design, composition patterns, styling strategy, headless libraries, docs/tests |
