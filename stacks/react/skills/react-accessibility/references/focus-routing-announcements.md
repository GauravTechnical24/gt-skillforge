# React accessibility: focus, routing, announcements, forms
Read when: fixing keyboard/screen-reader issues in a React app: focus after navigation, live regions, dialogs, error summaries, skip links, reduced motion, testing a11y in React.
Targets: React 19.2, WCAG 2.2 AA, `eslint-plugin-jsx-a11y`, axe-core. Framework router specifics noted where they differ (verify).

## Route changes (SPA/SSR hydration)
Browsers don't announce client-side navigation. On each route change: update `document.title`, move focus to the page `h1` (or `main` with `tabindex="-1"`), and optionally announce.
```tsx
function RouteAnnouncer() {
  const { pathname } = useLocation();                 // router-specific hook
  const ref = useRef<HTMLHeadingElement | null>(null);
  const first = useRef(true);
  useEffect(() => {
    if (first.current) { first.current = false; return; }       // don't steal focus on initial load
    document.querySelector<HTMLElement>("h1")?.focus({ preventScroll: false });
  }, [pathname]);
  return null;
}
// each page: <h1 tabIndex={-1}>Orders</h1>  (outline off only for programmatic focus targets via :focus:not(:focus-visible))
```
Frameworks: Next App Router includes a route announcer and focus handling; React Router has `<ScrollRestoration/>` but focus management is on you; TanStack Router: use `onRendered`/effect (verify). Titles: framework metadata APIs or React 19 `<title>` in the page component.

## Live regions
```tsx
export function Status({ message }: { message: string }) {
  return <div role="status" aria-live="polite" aria-atomic="true" className="sr-only">{message}</div>;   // always mounted
}
```
Mount the region once at the app/page level and update its text; don't conditionally render the region itself. Use `role="alert"` for blocking errors. Announce: async results counts ("12 results"), save confirmations, route loading finished. Don't announce every keystroke or duplicate visible focus changes. Toast libraries: pick one that renders in a live region and is dismissible with keyboard; don't auto-dismiss errors.

## Dialogs, popovers, menus
Prefer native `<dialog>` via ref (`ref.current?.showModal()`) or headless libraries (Radix/React Aria/Base UI) that handle focus trap, Esc, inert background and focus return. Checklist for custom overlays: label (`aria-labelledby`), initial focus, trap, Esc, return focus to trigger, scroll lock, `inert` on siblings, backdrop click optional. Portal to `body` but keep logical order. For disclosure menus (site nav) use buttons with `aria-expanded` + list of links, not `role="menu"`.
```tsx
function Modal({ open, onClose, title, children }: Props) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => { const d = ref.current; if (!d) return; if (open && !d.open) d.showModal(); if (!open && d.open) d.close(); }, [open]);
  return <dialog ref={ref} aria-labelledby="m-title" onClose={onClose}><h2 id="m-title">{title}</h2>{children}</dialog>;
}
```

## Forms (React specifics)
- `<label htmlFor>` with `useId()` for stable ids (`const id = useId()`): never hardcode duplicate ids in reusable components.
- Errors: `aria-invalid`, `aria-describedby={`${id}-err`}`, error text rendered (not only on blur), error summary with links; after a failed submit focus the first invalid field or the summary (`useEffect` keyed to submit count).
- Pending: `aria-disabled`/`aria-busy`, not removing the button from the tab order mid-submit.
- Group radios/checkboxes in `fieldset/legend`.

## Component semantics
| Do | Don't |
|---|---|
| `<button onClick>` / `<a href>` / `<Link>` | `<div onClick>`, `<a onClick>` without href |
| `aria-label` on icon-only buttons; `aria-hidden` on decorative SVG | empty buttons |
| `aria-expanded` + `aria-controls` on disclosure triggers | custom toggles without state |
| `<ul>`/`<li>` for lists, `<table>` for data | divs for everything |
| Real headings in order | styled `div`s |
| `alt` text from content (empty if decorative) | `alt="image"` |
Fragment-based components must not break landmark/heading structure; every page has one `h1` and a `main`.

## Keyboard
Everything focusable in logical order (DOM order = visual order; avoid positive `tabindex`); visible `:focus-visible`; custom widgets follow APG key maps (use libraries); roving tabindex for toolbars/tabs/grids; Esc closes overlays; no keyboard traps; `onKeyDown` handlers respect `isComposing` and modifier keys; drag-and-drop has keyboard alternative.

## Motion and preferences
`useReducedMotion` hook via `matchMedia("(prefers-reduced-motion: reduce)")` with `useSyncExternalStore`; disable parallax/auto-play; animation libraries: Framer Motion `MotionConfig reducedMotion="user"`. Respect `prefers-color-scheme` and `forced-colors`.

## Linting and testing
- `eslint-plugin-jsx-a11y` recommended (flat config) catches missing alt/labels/roles; treat as errors.
- Component tests: `getByRole` queries are an a11y test; add `toHaveAccessibleName`.
- axe: `vitest-axe`/`jest-axe` per component state, `@axe-core/playwright` per route; Storybook a11y addon.
- Manual: keyboard walkthrough per PR touching interactive UI; screen reader smoke test on releases; 200% zoom/320px reflow.
- Dev: `@axe-core/react` is deprecated for React 18+ (verify); prefer browser extensions (axe DevTools) and Playwright.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Screen reader silent after navigation | no title/focus update | focus `h1`, set title |
| Live region not read | conditionally rendered with content | keep mounted, change text |
| Duplicate `id` warnings | hardcoded ids in repeated components | `useId` |
| Focus lost after item removal | element unmounted | focus next item/list heading in effect |
| Dialog content reachable behind overlay | no inert/modal | `showModal()` or library |
| Clickable card with nested links | whole-card `onClick` | one main link stretched via CSS `::after`, other controls above |
| Placeholder-only labels | design shortcut | visible label |

## Checklist
- [ ] Route change: title + focus + (optional) announcement
- [ ] One persistent live region; errors reachable and announced
- [ ] Overlays via `dialog` or vetted headless lib
- [ ] `useId` labels; errors linked; first error focused
- [ ] jsx-a11y lint, role-based tests, axe in CI, manual keyboard pass
