# Native HTML forms and constraint validation
Read when: building or fixing forms in plain HTML/JS (or any framework): input types, autocomplete, validation, error UX, file uploads, submission.
Targets: HTML constraint validation API, WCAG 2.2 (3.3.x, 1.3.5). `:user-invalid`/`:user-valid` Baseline (verify targets).

## Field anatomy
```html
<form action="/signup" method="post" novalidate>
  <div class="field">
    <label for="email">Email</label>
    <input id="email" name="email" type="email" autocomplete="email" inputmode="email"
           required aria-describedby="email-hint email-err" spellcheck="false">
    <p id="email-hint" class="hint">We send receipts here.</p>
    <p id="email-err" class="error" hidden></p>
  </div>
  <fieldset>
    <legend>Plan</legend>
    <label><input type="radio" name="plan" value="free" required> Free</label>
    <label><input type="radio" name="plan" value="pro"> Pro</label>
  </fieldset>
  <button type="submit">Create account</button>
</form>
```
- Visible `<label>` always (placeholder is not a label). Group radios/checkbox sets with `fieldset/legend`.
- Mark optional or required consistently; `required` + visible cue (not color alone).
- Never block paste; no `autocomplete="off"` on credentials/addresses.

## Type, inputmode, autocomplete
| Data | Markup |
|---|---|
| Email | `type=email autocomplete=email` |
| Password new/current | `type=password autocomplete=new-password` / `current-password` |
| One-time code | `inputmode=numeric autocomplete=one-time-code` (+ `pattern="\d{6}"`) |
| Phone | `type=tel autocomplete=tel` |
| Name/address/card | `autocomplete="given-name|family-name|street-address|postal-code|cc-number|cc-exp"` |
| Integers (not quantities) like ZIP | `inputmode=numeric`, `type=text` (preserves leading zeros) |
| Number with steppers | `type=number min max step` only for true quantities |
| Date | `type=date` (check UX/locale), or three selects for DOB |
| Search | `type=search` + `enterkeyhint=search` |
| URL | `type=url` |

## Constraint validation API
```js
const form = document.querySelector("form");
form.addEventListener("submit", (e) => {
  const invalid = [...form.elements].filter((el) => el.willValidate && !el.checkValidity());
  if (!invalid.length) return;
  e.preventDefault();
  for (const el of invalid) showError(el, messageFor(el.validity, el));
  invalid[0].focus();                       // move focus to first error
  summary.textContent = `${invalid.length} fields need attention`;
});
function messageFor(v, el) {
  if (v.valueMissing) return `${el.labels[0].textContent} is required`;
  if (v.typeMismatch) return "Enter a valid email address, like name@example.com";
  if (v.tooShort) return `Use at least ${el.minLength} characters`;
  return el.validationMessage;
}
function showError(el, msg) {
  el.setAttribute("aria-invalid", "true");
  const p = document.getElementById(`${el.id}-err`); p.textContent = msg; p.hidden = false;
}
```
- Use `novalidate` only when you render your own messages; keep native attributes (`required`, `pattern`, `min`, `maxlength`) as the declarative source.
- Custom rules: `el.setCustomValidity("Passwords differ")`, clear with `setCustomValidity("")` on input.
- Validate on blur (after first touch) and on submit; clear an error as soon as fixed. CSS: `input:user-invalid { border-color: var(--color-danger) }`.
- Error text: what's wrong + how to fix, tied via `aria-describedby`; error summary at top with links to fields for long forms; announce with `role="alert"` (once).

## Submission
- Progressive enhancement: `<form method="post" action>` works without JS; enhance with `fetch(new FormData(form))`.
- Disable/guard double submit (set `aria-disabled` and ignore repeats rather than `disabled` which drops focus). Idempotency key for payments.
- Preserve user input on server-side errors (re-render values, never passwords).
- CSRF token or SameSite cookies for state-changing posts; validate everything server-side again; rate limit; honeypot or proof-of-work before CAPTCHAs; avoid CAPTCHAs that block assistive tech (WCAG 3.3.8).
- Redirect after POST (PRG) to avoid resubmission.

## File uploads
```html
<input type="file" name="doc" accept="application/pdf,image/*" multiple capture="environment">
```
`accept` is a hint, not security: validate type/size server-side by content. Show selected file names and a remove action; progress via `fetch` + streams/XHR; large files: chunked/resumable (tus) or presigned object storage URLs.

## Autosave, dirty state
Warn on leaving unsaved changes via `beforeunload` only when dirty (it hurts bfcache otherwise: add/remove listener dynamically). Draft autosave to `localStorage` must not store secrets.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Error not announced | text inserted without live/focus | focus first invalid + summary `role=alert` |
| Mobile keyboard wrong | wrong `type`/`inputmode` | set both |
| Leading zeros lost | `type=number` for ZIP/phone | `type=text inputmode=numeric` |
| Password manager fails | missing `name`/`autocomplete`, fields rebuilt | stable names, correct tokens |
| `:invalid` styles show on load | pseudo-class matches before interaction | `:user-invalid` |
| Enter submits wrong button | first button in DOM is "Cancel" | order or `form` attribute; make primary submit first |
| Pattern fails silently | missing `title`/message | custom message via validity |

## Checklist
- [ ] Label, name, type, autocomplete, inputmode on every field
- [ ] Errors: specific, linked, focus moved, not color-only
- [ ] Works without JS; server validates; double-submit handled
- [ ] Uploads validated server-side; paste allowed
