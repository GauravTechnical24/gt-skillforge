---
name: html-forms
description: Use when building or fixing HTML forms: input types, autocomplete, constraint validation, error messages, multi-step flows, comboboxes, file uploads, passwords and accessible submission.
---

# HTML forms

## Quick rules
- Visible `<label for>` on every field (placeholder is not a label); group sets with `fieldset/legend`.
- Set `name`, `type`, `autocomplete` (exact tokens), `inputmode` on every field; never `autocomplete="off"` on credentials or addresses; never block paste.
- ZIP/phone/ID codes are `type="text"` with `inputmode="numeric"` (keeps leading zeros); `type="number"` only for true quantities.
- Declarative constraints first (`required`, `pattern`, `min`, `maxlength`); use `novalidate` only when rendering your own messages via the Constraint Validation API.
- Validate on blur after first touch and on submit; style with `:user-invalid`; on failure focus the first invalid field and show a linked error summary for long forms.
- Error text says what is wrong and how to fix it; linked by `aria-describedby`; `aria-invalid="true"`; not color-only.
- Forms work without JS (`method`/`action`), enhanced with `fetch(new FormData(form))`; redirect after POST.
- Guard double submit with `aria-disabled` plus ignore, not `disabled`; idempotency keys for payments.
- Server validates everything again; preserve user input (never passwords) on errors; CSRF protection; rate limit.
- Use native `<select>`/radios for small sets; a combobox follows the ARIA Authoring Practices pattern or a tested library for large/remote sets.
- Dates: send ISO 8601; card data only through the payment provider's hosted fields.
- Multi-step forms: heading per step, focus moves to it, state in URL/server draft, review step before submit.
- Targets >= 24 px (prefer 44 px on touch); inputs `font-size >= 16px`.
- File inputs: `accept` is a hint only; validate type/size by content on the server; show progress and remove action.

## Decision table
| Need | Use |
|---|---|
| 2-6 choices | radio group |
| 7-100 choices | native `select` |
| Remote search/large list | APG combobox or library |
| Free text suggestions | `input` + `datalist` |
| Sensitive one-time code | `inputmode=numeric autocomplete=one-time-code` |

## References
| File | Read when |
|---|---|
| `references/native-forms-validation.md` | field markup, input types, constraint validation code, submission, uploads |
| `references/form-ux-patterns.md` | wizards, comboboxes/search, dates, addresses/payments, password and anti-spam UX |
