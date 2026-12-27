# Semantic HTML structure and landmarks
Read when: building or reviewing page skeletons, choosing elements, fixing heading/landmark problems, or using dialog/popover/details instead of custom widgets.
Targets: HTML Living Standard, WCAG 2.2 AA. Browser support claims: check MDN/Baseline before use.

## Page skeleton
```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Orders - Acme</title>
  <meta name="color-scheme" content="light dark">
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header><nav aria-label="Primary">…</nav></header>
  <main id="main" tabindex="-1">
    <h1>Orders</h1>
    <section aria-labelledby="open-h"><h2 id="open-h">Open orders</h2>…</section>
  </main>
  <footer>…</footer>
</body>
</html>
```
Never put `user-scalable=no` or `maximum-scale=1` in viewport (blocks zoom, WCAG 1.4.4).

## Element choice table
| Need | Use | Not |
|---|---|---|
| Trigger an action | `<button type="button">` | `div`/`a href="#"` with click |
| Navigate | `<a href>` | `button` with `location.href` |
| Tabular data | `table`, `caption`, `th scope` | CSS grid of divs |
| Group related inputs | `fieldset` + `legend` | bold paragraph |
| Disclosure | `<details><summary>` | JS accordion for simple cases |
| Modal | `<dialog>` + `showModal()` | div + focus-trap lib |
| Menu/tooltip/popup | `popover` attribute (+ `popovertarget`) | positioned div + click-outside JS |
| Progress/meter | `<progress>`, `<meter>` | styled div |
| Time | `<time datetime>` | plain text |
| Lists | `ul/ol/dl` | `br`-separated text |
| Emphasis | `strong`/`em` | `b`/`i` for meaning |

## Landmarks
- One `main`; one top-level `header`/`footer` (scoped inside `article`/`section` they lose landmark role).
- Multiple `nav` get distinct `aria-label`s ("Primary", "Breadcrumb", "Footer").
- `section` is a landmark only when it has an accessible name; do not name every section.
- `aside` for complementary content; `search` element (or `role="search"`) for site search.

## Headings
One `h1` per page/view (SPAs: update it on route change). No skipped levels. Choose level by outline, style with CSS. Headings must describe the following content (screen-reader users navigate by them).

## Dialog and popover
```html
<dialog id="confirm" aria-labelledby="c-title">
  <form method="dialog">
    <h2 id="c-title">Delete project?</h2>
    <button value="cancel">Cancel</button>
    <button value="ok" autofocus>Delete</button>
  </form>
</dialog>
<script type="module">
  const d = document.querySelector("#confirm");
  openBtn.addEventListener("click", () => d.showModal());   // modal: inert background, Esc closes, focus restored
  d.addEventListener("close", () => console.log(d.returnValue));
</script>
```
- Use `showModal()` (not the `open` attribute) for modals. Return focus to the trigger on close (browsers do; verify in your test matrix).
- `popover="auto"` gives light-dismiss and top-layer; `popover="manual"` for toasts. Popovers are not modal; still manage `aria-expanded` on custom triggers if not using `popovertarget`.
- Style backdrop with `dialog::backdrop`; prevent body scroll with `body:has(dialog[open]) { overflow: hidden }`.

## Images, media, links
- `alt` describes purpose, not appearance; decorative `alt=""`; icons inside labelled buttons get `aria-hidden="true"` on the SVG.
- Informative SVG: `role="img"` + `<title>`; complex charts: adjacent text summary or data table.
- Video: captions (`<track kind="captions">`), no autoplay with sound, controls visible.
- Link text must make sense out of context ("Download invoice (PDF, 120 KB)", not "click here"). `target="_blank"` needs `rel="noopener"` (implicit now, still keep) and a visible/announced cue.

## Language and text
`lang` on `<html>` and on foreign phrases; `dir="rtl"` where needed; `<abbr title>` sparingly; do not justify text; line length 45-80ch (`max-inline-size: 70ch`).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Screen reader reads "clickable" for div | div with onclick | use `button` |
| Focus lost after route change | SPA swaps DOM | move focus to `h1`/`main` (`tabindex="-1"`), update `document.title` |
| Page scrolls behind modal | `<dialog open>` set via attribute | `showModal()` |
| Two "banner" landmarks | `header` nested at body level twice | one page header only |
| Skip link invisible when focused | `display:none` | visually-hide until `:focus` |
| Layout table read as data | table used for layout | CSS grid/flex |

## Checklist
- [ ] `lang`, `title`, viewport (zoomable), one `main`, one `h1`
- [ ] Landmarks labelled when repeated; skip link works
- [ ] Every interactive element is a native control or has role, name, state, keyboard support
- [ ] No heading level skips; link text meaningful
- [ ] Dialogs via `showModal()`; focus returns to trigger
