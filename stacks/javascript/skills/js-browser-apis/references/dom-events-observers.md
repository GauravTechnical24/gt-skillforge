# DOM, events, observers and web components
Read when: writing vanilla DOM code, event delegation, observers (intersection/resize/mutation), custom elements, or fixing memory leaks and layout thrash in browser JS.
Targets: evergreen browsers. Check MDN/Baseline for `Navigation API`, `popover`, `CloseWatcher`, declarative shadow DOM details (verify).

## DOM rules
| Do | Avoid |
|---|---|
| `textContent`, `append()`, `createElement`, `<template>` cloning | `innerHTML` with any untrusted string |
| `el.replaceChildren(...nodes)` to re-render | remove loops |
| Toggle classes/`dataset`/`hidden`/`aria-*` for state | inline style strings |
| `querySelector` once, cache references | repeated queries in loops |
| `closest()` in delegated handlers | per-item listeners on long lists |
| DocumentFragment / batch writes | interleaved reads and writes (layout thrash) |
Untrusted HTML: sanitize with DOMPurify, or the Sanitizer API / `setHTML()` where supported (verify), or Trusted Types policy enforced by CSP `require-trusted-types-for 'script'`.

## Events
```js
const ac = new AbortController();
list.addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-action]");
  if (!btn || !list.contains(btn)) return;
  actions[btn.dataset.action]?.(btn);
}, { signal: ac.signal });
window.addEventListener("resize", onResize, { passive: true, signal: ac.signal });
// teardown: ac.abort()  -> all listeners removed
```
- Delegate for dynamic lists; `{ passive: true }` for scroll/touch/wheel; `{ once: true }` for one-offs.
- `pointer` events over mouse/touch; `keydown` for shortcuts (respect `e.isComposing`, modifiers, don't hijack browser/AT keys); `input` for live value, `change` on commit; `submit` on the form not the button.
- `e.preventDefault()` only when needed; never block default scrolling with non-passive listeners.
- Custom events: `el.dispatchEvent(new CustomEvent("cart:add", { detail: { id }, bubbles: true, composed: true }))`.
- Debounce/throttle high-frequency handlers; coalesce visual updates with `requestAnimationFrame`.

## Observers (replace scroll/resize polling)
```js
const io = new IntersectionObserver((entries) => {
  for (const e of entries) if (e.isIntersecting) { load(e.target); io.unobserve(e.target); }
}, { rootMargin: "200px 0px", threshold: 0 });
document.querySelectorAll("[data-lazy]").forEach((el) => io.observe(el));

new ResizeObserver(([entry]) => layout(entry.contentBoxSize[0].inlineSize)).observe(panel);   // not window.resize for component sizing
new MutationObserver(cb).observe(root, { childList: true, subtree: true });                   // last resort; scope narrowly
```
Always `disconnect()` on teardown. Prefer CSS (container queries, `:has`, `position: sticky`, `scroll-snap`) when it replaces an observer.

## Layout thrash
Reading layout (`offsetHeight`, `getBoundingClientRect`, `scrollTop`) after writing styles forces sync reflow. Batch: read all, then write all; or use `rAF`. Use `content-visibility: auto`, CSS `contain`, virtualization for long lists. Measure with DevTools Performance (look for "Forced reflow").

## Custom elements (framework-free components)
```js
class RatingStars extends HTMLElement {
  static observedAttributes = ["value"];
  #root = this.attachShadow({ mode: "open" });
  connectedCallback() { this.render(); }
  attributeChangedCallback() { if (this.isConnected) this.render(); }
  get value() { return Number(this.getAttribute("value") ?? 0); }
  set value(v) { this.setAttribute("value", String(v)); }
  render() { this.#root.innerHTML = `<style>:host{display:inline-block}</style><span role="img" aria-label="${this.value} of 5">${"★".repeat(this.value)}</span>`; }
}
customElements.define("rating-stars", RatingStars);
```
(the `innerHTML` here interpolates only a number coerced via `Number`; never interpolate raw attributes.)
- Name needs a hyphen; define once; do work in `connectedCallback`, clean up in `disconnectedCallback`.
- Form-associated: `static formAssociated = true` + `attachInternals()` for inputs participating in forms and validation.
- Shadow DOM isolates styles; expose theming via CSS custom properties and `::part()`; slots for content; accessibility tree still flows (ARIA references can't cross shadow boundaries: use `ElementInternals`/same-root ids).
- SSR/declarative shadow DOM: `<template shadowrootmode="open">` (verify support for your targets). Libraries: Lit for ergonomics.

## Navigation and history
`history.pushState` + `popstate` for client routing; `Navigation API` (`navigation.navigate`, `navigate` event) is available in Chromium (Baseline status: verify). Restore scroll and focus on route change; update `document.title`.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Memory grows after view changes | listeners/observers never removed | `AbortController` signal; `disconnect()` |
| Click handler doesn't fire on new items | listeners bound before insertion | delegation |
| XSS via template string | `innerHTML` + user data | `textContent`/DOM APIs/sanitizer |
| Janky scroll | non-passive listeners / sync layout in handler | passive, rAF |
| Custom element renders twice | `connectedCallback` re-run on move | idempotent render |
| IME input broken | handling `keydown` Enter during composition | check `e.isComposing` |

## Checklist
- [ ] No `innerHTML` with untrusted data; Trusted Types where feasible
- [ ] One teardown path per component (`AbortController`)
- [ ] Observers over polling; passive listeners
- [ ] Reads/writes batched; no forced reflow in hot paths
