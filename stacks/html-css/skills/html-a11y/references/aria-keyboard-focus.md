# ARIA, keyboard and focus management
Read when: building custom widgets (tabs, combobox, menu, disclosure), live regions, focus handling in SPAs, or auditing keyboard access.
Targets: WAI-ARIA 1.2 / ARIA Authoring Practices, WCAG 2.2 AA.

## ARIA rules (in order)
1. Use a native element if one exists. 2. Do not change native semantics (`<h2 role="tab">` is wrong). 3. Every interactive ARIA role must be keyboard operable. 4. Never `aria-hidden="true"` on focusable elements. 5. Every interactive element has an accessible name.

Accessible name order: `aria-labelledby` > `aria-label` > native label/content > `title`. Name must contain the visible text (WCAG 2.5.3 Label in Name).

## Common attributes
| Attribute | Use |
|---|---|
| `aria-expanded` | on the trigger of a disclosure/menu/accordion |
| `aria-controls` | optional hint; weak support, do not rely on it |
| `aria-current="page"` | current nav link; `step`, `date` variants |
| `aria-pressed` | toggle button (`button` stays a button) |
| `aria-selected` | tabs, options in listbox |
| `aria-invalid` + `aria-describedby` | field error |
| `aria-busy` | region updating |
| `aria-live="polite"` | status messages; `assertive` only for urgent errors |
| `aria-modal` | not needed with `<dialog>.showModal()` |
| `inert` attribute | make a subtree non-interactive/hidden from AT (background of custom modals) |

## Live regions
```html
<div id="status" role="status" aria-live="polite" aria-atomic="true"></div>
<script>statusEl.textContent = "3 results found";</script>
```
Container must exist in the DOM before content changes. Use `role="status"` for results/saved toasts, `role="alert"` for errors. Clear and reset text to re-announce identical messages. Do not put focusable content inside toasts that vanish by timer (WCAG 2.2.1).

## Keyboard map for custom widgets
| Widget | Keys |
|---|---|
| Button | Enter, Space |
| Link | Enter |
| Tabs | Left/Right (or Up/Down) move + activate or focus; Home/End; only active tab in tab order (roving `tabindex`) |
| Menu | Up/Down, Home/End, Esc closes + returns focus, type-ahead |
| Combobox | Down opens, Up/Down moves via `aria-activedescendant`, Enter selects, Esc closes |
| Dialog | Tab cycles inside (native `dialog` does it), Esc closes |
| Listbox/radio group | arrows move selection |
Follow the APG pattern for the exact widget; do not invent keys.

## Roving tabindex sketch
```js
function rove(list) {
  const items = [...list.querySelectorAll('[role="tab"]')];
  list.addEventListener("keydown", (e) => {
    const i = items.indexOf(document.activeElement);
    const next = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: items.length - 1 }[e.key];
    if (next === undefined) return;
    e.preventDefault();
    const t = items[(next + items.length) % items.length];
    items.forEach((el) => el.tabIndex = el === t ? 0 : -1);
    t.focus();
  });
}
```

## Focus management
- Visible focus: `:focus-visible { outline: 3px solid Highlight; outline-offset: 2px }`; never `outline: none` without replacement. WCAG 2.2: focus not obscured by sticky headers (`scroll-padding-top`), target size >= 24x24 CSS px (2.5.8).
- After in-page navigation or content swap: focus the new heading/container (`tabindex="-1"`), not `body`.
- After delete: focus the next item or the list heading.
- Modal open: focus first control or the dialog; close: restore to trigger.
- Don't autofocus on page load except in dialogs/search pages where it is the main task.
- Drag-and-drop needs a non-drag alternative (WCAG 2.5.7); gestures need single-pointer alternative.

## Motion and preferences
```css
@media (prefers-reduced-motion: reduce) { *, ::before, ::after { animation-duration: .01ms !important; scroll-behavior: auto !important; transition-duration: .01ms !important } }
@media (forced-colors: active) { .btn { border: 1px solid ButtonText } }
```
Test forced-colors (Windows High Contrast): rely on borders/`currentColor`, not background images for meaning.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Name read twice | `aria-label` plus visible text duplicated | single source; label via `aria-labelledby` |
| Live message silent | region inserted with content | pre-render empty region |
| Tab skips custom control | missing `tabindex="0"` on non-native | use native element |
| Esc doesn't close popup | no key handler | handle keydown on container; return focus |
| `aria-hidden` element still focusable | focusable child | remove from tab order or use `inert` |
| `role="menu"` on site nav | menu role = app menu | use `nav` + disclosure buttons |

## Checklist
- [ ] Tab through the whole page; order matches visual order; focus always visible
- [ ] Every custom widget matches an APG pattern and its keys
- [ ] Status changes announced once; errors reachable
- [ ] Reduced motion and forced-colors honoured
- [ ] No keyboard traps; Esc closes overlays
