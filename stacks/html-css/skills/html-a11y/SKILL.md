---
name: html-a11y
description: Use for semantic HTML and web accessibility: landmarks, headings, dialog/popover, ARIA, keyboard and focus, WCAG 2.2 AA checks and automated axe testing.
---

# HTML and accessibility

## Quick rules
- Native element first: `button` for actions, `a href` for navigation, `label` bound to every control, `fieldset/legend`, `table` for data, `dialog`/`popover` for overlays. ARIA only to fill gaps; no `div` buttons.
- One `h1` per view; heading levels in order; one `main`; label repeated landmarks; skip link; `lang` on `<html>`; zoomable viewport (no `user-scalable=no`).
- Every interactive element has a name, role, state and keyboard operation (Tab, Enter/Space, Esc, arrows per APG pattern).
- Visible `:focus-visible` outline; never `outline: none` without a replacement; focus not hidden under sticky UI; targets >= 24x24 CSS px.
- Modals: `<dialog>.showModal()`; return focus to the trigger; SPA route change moves focus to the new `h1`/`main` and updates `document.title`.
- Images: `alt` states purpose, `alt=""` when decorative; explicit `width`/`height`; icon-only buttons need an accessible name.
- Forms: visible labels, correct `type`/`autocomplete`, errors linked by `aria-describedby`, not color-only; server validation always (see html-forms).
- Status messages in a pre-rendered `role="status"` region; errors `role="alert"` once.
- Contrast: text 4.5:1, large text and UI 3:1, in every theme; text resizes to 200%; reflow at 320 px.
- Honour `prefers-reduced-motion`, `forced-colors`; no autoplay motion > 5 s without a pause control.
- Never `aria-hidden` on focusable elements; use `inert` for off-screen/background content.
- Test: axe in CI (wcag2a/aa/22aa tags), keyboard-only pass, one screen reader (VoiceOver or NVDA), 200% zoom.

## Decision table
| Task | Go to |
|---|---|
| Page skeleton, landmarks, elements, dialog/popover | `references/semantic-structure.md` |
| Custom widget, live regions, focus handling | `references/aria-keyboard-focus.md` |
| Audit, CI axe setup, WCAG 2.2 additions | `references/wcag-testing.md` |
| Form fields and validation | skill html-forms |
| Metadata and indexing | skill html-seo |

## References
| File | Read when |
|---|---|
| `references/semantic-structure.md` | building page structure, picking elements, using dialog/popover/details |
| `references/aria-keyboard-focus.md` | custom widgets, ARIA attributes, key maps, live regions, focus management |
| `references/wcag-testing.md` | auditing, writing axe/Playwright checks, WCAG 2.2 criteria, reporting findings |
