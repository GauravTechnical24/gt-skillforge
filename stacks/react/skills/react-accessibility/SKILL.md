---
name: react-accessibility
description: Use for accessibility in React apps: focus and title on route change, live regions, dialogs, form errors, accessible tabs/combobox/tooltip/table patterns, jsx-a11y, axe and keyboard testing.
---

# React accessibility

## Quick rules
- Native elements first (`button`, `a`/router `Link`, `dialog`, `details`, `select`); no `div onClick`; no `a` without `href`.
- On client-side route change: update the title, move focus to the page `h1` (`tabIndex={-1}`) or `main`, skip the initial load; each page has one `h1` and one `main`.
- Keep one persistent live region mounted (`role="status"`, `aria-live="polite"`, `aria-atomic`); change its text; use `role="alert"` only for blocking errors; don't announce every keystroke.
- Labels via `<label htmlFor>` with `useId()` ids; errors with `aria-invalid` + `aria-describedby`; after a failed submit focus the first invalid field or an error summary.
- Overlays: native `<dialog>` with `showModal()` or a vetted headless library (focus trap, Esc, inert background, focus return); disclosure navigation uses buttons with `aria-expanded`, not `role="menu"`.
- Adopt headless libraries (Radix, React Aria, Base UI) for tabs, combobox, menu, tooltip, tree, grid; style them, don't reimplement the interaction.
- Follow APG key maps; roving `tabIndex` for composite widgets; DOM order equals visual order; no positive `tabindex`; Esc closes overlays; respect `e.isComposing`.
- Icon-only buttons need an accessible name; decorative SVG `aria-hidden`; meaning never by color alone.
- After removing or moving an item, focus the next item or the list heading.
- Respect `prefers-reduced-motion` (hook via `useSyncExternalStore`), `forced-colors`, color scheme; tooltips and hover content are dismissible, hoverable and keyboard reachable (WCAG 1.4.13).
- Toasts live in a persistent region, don't auto-dismiss errors, pause on hover/focus.
- Lint with `eslint-plugin-jsx-a11y` as errors; role-based tests; axe per key state (component and Playwright); manual keyboard pass per PR, screen reader smoke test per release.
- Targets at least 24x24 CSS px; text contrast 4.5:1; reflow at 320 px.

## Decision table
| Need | Use |
|---|---|
| Simple disclosure | `details`/`summary` or button + `aria-expanded` |
| Modal | `dialog.showModal()` |
| Tabs/combobox/menu/tooltip | headless library |
| Status after async action | persistent live region |

## References
| File | Read when |
|---|---|
| `references/focus-routing-announcements.md` | route-change focus/title, live regions, dialogs, form errors, motion, lint and tests |
| `references/accessible-patterns.md` | tabs, combobox, accordion, tooltip, table, toast, skip link, build-vs-adopt |
