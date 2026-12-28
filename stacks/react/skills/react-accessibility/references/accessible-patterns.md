# Accessible React component patterns
Read when: implementing tabs, accordion, combobox/autocomplete, tooltip, data table, toast, skip link, or choosing between building and adopting headless components.
Targets: React 19.2; WAI-ARIA Authoring Practices (APG) patterns; React Aria Components, Radix UI, Base UI (verify current packages/majors).

## Build vs adopt
| Widget | Recommendation |
|---|---|
| Button, link, checkbox, radio, select, text input, details, dialog, progress | native HTML |
| Tabs, accordion, menu/menubar, combobox, listbox, tooltip, popover, slider, toast, tree, date picker, grid | adopt headless library (Radix/React Aria/Base UI/Ark) |
| One-off simple disclosure/accordion | `<details>`/`<summary>` or button + `aria-expanded` |
Own the styling, not the interaction logic.

## Tabs (APG) minimal
```tsx
function Tabs({ tabs }: { tabs: { id: string; label: string; panel: React.ReactNode }[] }) {
  const [active, setActive] = useState(tabs[0].id);
  const refs = useRef<Record<string, HTMLButtonElement | null>>({});
  const move = (i: number) => { const t = tabs[(i + tabs.length) % tabs.length]; setActive(t.id); refs.current[t.id]?.focus(); };
  return (<>
    <div role="tablist" aria-label="Account sections">
      {tabs.map((t, i) => (
        <button key={t.id} ref={(el) => { refs.current[t.id] = el; }} role="tab" id={`tab-${t.id}`} aria-selected={t.id === active}
          aria-controls={`panel-${t.id}`} tabIndex={t.id === active ? 0 : -1} onClick={() => setActive(t.id)}
          onKeyDown={(e) => { if (e.key === "ArrowRight") move(i + 1); else if (e.key === "ArrowLeft") move(i - 1); else if (e.key === "Home") move(0); else if (e.key === "End") move(tabs.length - 1); else return; e.preventDefault(); }}>
          {t.label}
        </button>))}
    </div>
    {tabs.map((t) => <div key={t.id} role="tabpanel" id={`panel-${t.id}`} aria-labelledby={`tab-${t.id}`} hidden={t.id !== active} tabIndex={0}>{t.panel}</div>)}
  </>);
}
```
(Illustrative; real projects should use a library: it handles RTL, vertical orientation, manual activation, ids.)

## Combobox / autocomplete
Needs: `role="combobox"` on the input, `aria-expanded`, `aria-controls` (listbox id), `aria-autocomplete`, `aria-activedescendant` pointing at the highlighted `role="option"`; Up/Down move, Enter selects, Esc closes/clears, typing filters; announce result count in a live region; remote data: debounce + abort stale requests. Use React Aria `ComboBox`, Downshift, Radix/Base UI Combobox (verify availability) rather than rolling your own. Simple suggestions: `<input list>` + `<datalist>`.

## Accordion
Buttons inside headings: `<h3><button aria-expanded aria-controls>Title</button></h3>`; panel `role="region"` with `aria-labelledby` only for few panels; Enter/Space toggles; optional arrow navigation. Native `<details name="group">` gives exclusive accordions without JS (verify support).

## Tooltip
Supplementary only (never the sole label): trigger has `aria-describedby` -> tooltip `role="tooltip"`; show on hover **and** focus; dismissible (Esc), hoverable, persistent while pointer is over (WCAG 1.4.13). Touch: don't rely on hover. Use library.

## Data table
Semantic `<table>` with `<caption>`, `<th scope="col|row">`; sortable headers as buttons with `aria-sort` on `th`; row selection checkboxes labelled by row; pagination as `nav aria-label="Pagination"` with `aria-current="page"`; virtualized tables need `aria-rowcount`/`aria-rowindex`; TanStack Table is headless: you supply the markup. Large grids with cell navigation use `role="grid"` and APG keys (library: AG Grid, React Aria `Table`).

## Toasts
Container is a persistent `role="region"` with `aria-label="Notifications"` and live region semantics; `role="status"` for info, `role="alert"` for errors; don't auto-dismiss messages needing action; pause timers on hover/focus; keyboard shortcut to reach them (e.g. F6 or a "Notifications" button); respect reduced motion.

## Skip link and landmarks (layout component)
```tsx
<a href="#main" className="skip-link">Skip to content</a>
<header>…</header><nav aria-label="Primary">…</nav>
<main id="main" tabIndex={-1}>{children}</main><footer>…</footer>
```
`.skip-link` visually hidden until focused. Provide one `main` per page.

## Images and icons
Icon component API: `<Icon name="trash" label="Delete" />` renders `role="img" aria-label` when `label` is provided, else `aria-hidden="true"`. Avoid icon-only buttons without names. Don't convey meaning with color only (add icon/text).

## Internationalization hooks
`lang` on `<html>` updated by locale; `dir="rtl"` support with logical CSS; announce language changes on inline foreign text via `lang` attribute; avoid string concatenation for sentences.

## Documentation contract per component
Role/element, name source, keys, focus behaviour, states announced, contrast tokens, reduced motion, tested AT combos. Include in Storybook docs.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Tabs unreachable by arrow keys | no roving tabindex | `tabIndex` active=0 others -1 + key handler |
| Combobox reads nothing on highlight | focus moves to option instead of `aria-activedescendant` | keep DOM focus on input |
| Tooltip not keyboard accessible | hover-only | show on focus, Esc to dismiss |
| Sorting state silent | icon-only indicator | `aria-sort` + visible text |
| Toast missed by screen readers | inserted container with content | persistent live region |
| Nested interactive elements | button inside link/clickable row | restructure, one primary action |

## Checklist
- [ ] Native elements first; headless library for complex widgets
- [ ] APG keyboard map honoured and tested
- [ ] Names/states/roles correct; live regions persistent
- [ ] Tooltips/toasts meet WCAG 1.4.13/2.2.1
- [ ] Per-component accessibility notes and tests
