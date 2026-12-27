# Form UX patterns: multi-step, search, selects, dates, inline editing
Read when: designing complex forms (wizards, address, payments, combobox/search, date entry) or improving completion rates and accessibility of existing ones.
Targets: HTML + small JS; framework agnostic. Verify support for `popover`, `<selectedcontent>`/customizable select, and `field-sizing` before relying on them.

## Layout rules
- Single column; label above field; related fields grouped; primary button last, left-aligned in LTR; secondary actions visually weaker.
- Field width hints at expected length (`inline-size: 6ch` for ZIP). Don't split a phone/credit card/date into many tiny inputs: one input with `autocomplete`.
- Ask only what is needed; make optional fields explicit ("optional"), not asterisks alone; progressive disclosure for rare cases (`<details>`).
- Buttons say the outcome ("Place order"), not "Submit".

## Multi-step (wizard)
| Rule | Detail |
|---|---|
| Each step is a heading + landmark | `<h2>Step 2 of 4: Shipping</h2>`; update `document.title`; move focus to the heading |
| Progress | `<ol>` with `aria-current="step"`; text "Step 2 of 4" not only visuals |
| State | persist in URL step + server/session draft; back button works |
| Validation | per step before advance; allow going back without data loss |
| Review | final summary with edit links; submit once |
Do not rely on client-only hidden fields for steps without server validation of the whole.

## Selects, comboboxes, search
| Need | Use |
|---|---|
| <= ~10 fixed options | radio group (visible options) |
| 10-100 options, single | native `<select>` (best mobile/a11y) |
| Large/remote list, free typing | combobox per APG (`role=combobox`, `aria-expanded`, `aria-controls`, `aria-activedescendant`, listbox) or `<input list>` + `<datalist>` for simple suggestions |
| Multi-select | checkbox list; or a tested library (React Aria, Radix, Downshift) |
| Search | `<form role="search">` with `type=search`, results region `aria-live=polite` "12 results", preserve query in URL |
Debounce remote suggestions (~200-300 ms), cancel stale requests with `AbortController`, show loading/empty states, support Esc to close and clear.

## Dates and times
Prefer typed entry (`type=text inputmode=numeric` with format hint "DD/MM/YYYY") for known dates like DOB; `type=date` for scheduling is fine on mobile; store ISO 8601 (`YYYY-MM-DD`), send UTC timestamps with zone; parse with `Temporal`/`Intl.DateTimeFormat` where available (verify browser support). Never infer meaning from locale on the server: send ISO.

## Addresses and payments
Use `autocomplete` tokens with `shipping`/`billing` prefixes (`shipping postal-code`); country first drives formats; don't validate names or addresses with strict regex; use the payment provider's hosted fields/Elements so card data never touches your servers (PCI scope).

## Inline editing / autosave
Click-to-edit is a button revealing an input with Save/Cancel; Esc cancels; announce "Saved" via `role=status`; optimistic UI must roll back and say why. Use `contenteditable` rarely (rich text editors only).

## Feedback and states
| State | Pattern |
|---|---|
| Loading | disable action via `aria-disabled`, show spinner text "Saving…" |
| Success | `role=status` message + next step; redirect after POST |
| Error (field) | inline, linked; (form) summary; (network) retry button, keep input |
| Empty/zero | explain and offer action |
Time limits: warn and allow extension (WCAG 2.2.1).

## Passwords and auth forms
Show/hide toggle (a real `button` with `aria-pressed`), allow paste, no composition rules that block passphrases (length >= 8, prefer 12+, check breached list), `autocomplete` tokens, separate login/signup, generic failure message, passkeys/WebAuthn (`autocomplete="username webauthn"`) as an option, "Forgot password" visible.

## Anti-spam without hurting users
Honeypot hidden with `aria-hidden` + `tabindex=-1` + `autocomplete=off`; server rate limits; time-to-submit heuristic; privacy-friendly challenge (Turnstile/hCaptcha) only when needed; provide an accessible alternative.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Users lose wizard data on back | state in JS memory | persist per step |
| Screen reader says "edit, blank" | placeholder-only label | real label |
| Custom select unusable by keyboard | div-based | native select or APG combobox |
| Autofill fills wrong fields | duplicate/misnamed `autocomplete` | correct tokens + sections |
| Date parsed wrong across locales | free-text local format sent to server | ISO value |
| Abandonment high on mobile | tiny targets, wrong keyboards | 44px targets, right `inputmode` |

## Checklist
- [ ] Single column, labelled, grouped, outcome-named buttons
- [ ] Wizard: headings, focus, URL state, review step
- [ ] Combobox/select follows native or APG behaviour
- [ ] ISO formats on the wire; card data via provider fields
- [ ] Success/error/loading states all designed
